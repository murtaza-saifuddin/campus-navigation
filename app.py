import os
from flask import Flask, jsonify, render_template, request
import mysql.connector
from mysql.connector import Error

from dsa_engine import CampusNavigator, build_demo_campus

app = Flask(__name__)

# Local defaults (XAMPP / MySQL Workbench). Override via env vars for cloud deploy.
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", 3306)),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "campus_nav_db"),
}

campus = CampusNavigator(max_nodes=50)
db_connected = False
db_message = "Initializing..."


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def load_campus_state():
    """Load locations, edges & LIFO history from MySQL, or fallback to demo map."""
    global campus, db_connected, db_message
    nav = CampusNavigator(max_nodes=50)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # 1. Load Locations into 1D Array, BST & Circular Tour
        cursor.execute(
            "SELECT node_id, name, zone_code, category, x_coord, y_coord, floor_level "
            "FROM locations ORDER BY node_id ASC"
        )
        for row in cursor.fetchall():
            nav.add_location(
                node_id=row["node_id"],
                name=row["name"],
                zone_code=row["zone_code"],
                category=row["category"],
                x_coord=row["x_coord"],
                y_coord=row["y_coord"],
                floor_level=row["floor_level"],
            )

        # 2. Load Edges into 2D Matrices (distance & time)
        cursor.execute(
            "SELECT from_node, to_node, distance_m, travel_time_sec, corridor_name, is_indoor "
            "FROM edges ORDER BY edge_id ASC"
        )
        for row in cursor.fetchall():
            nav.add_path(
                from_node=row["from_node"],
                to_node=row["to_node"],
                distance_m=row["distance_m"],
                travel_time_sec=row["travel_time_sec"],
                corridor_name=row["corridor_name"],
                is_indoor=bool(row["is_indoor"]),
            )

        # 3. Load recent history oldest -> newest so latest lands on Stack TOP (LIFO)
        cursor.execute(
            "SELECT h.history_id, h.start_node, h.end_node, h.algorithm_used, "
            "h.total_distance_m, h.total_time_sec, h.hops_count, "
            "l1.name AS from_name, l2.name AS to_name "
            "FROM search_history h "
            "JOIN locations l1 ON h.start_node = l1.node_id "
            "JOIN locations l2 ON h.end_node = l2.node_id "
            "ORDER BY h.history_id DESC LIMIT 20"
        )
        rows = cursor.fetchall()
        rows.reverse()
        for r in rows:
            nav.history_stack.push({
                "history_id": r["history_id"],
                "from_id": r["start_node"],
                "to_id": r["end_node"],
                "from_name": r["from_name"],
                "to_name": r["to_name"],
                "mode": r["algorithm_used"],
                "distance_m": r["total_distance_m"],
                "time_sec": r["total_time_sec"],
                "hops": r["hops_count"],
            })

        cursor.close()
        conn.close()

        campus = nav
        db_connected = True
        db_message = f"MySQL Connected ({DB_CONFIG['database']})"

    except Error as err:
        campus = build_demo_campus()
        db_connected = False
        db_message = f"Demo Fallback (MySQL offline: {err.msg})"


def save_history_to_db(result):
    if not db_connected:
        return
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO search_history "
            "(start_node, end_node, algorithm_used, total_distance_m, total_time_sec, hops_count) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (
                result["path"][0],
                result["path"][-1],
                result["algorithm"][:20],
                result["total_distance_m"],
                result["total_time_sec"],
                result["hops"],
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Error:
        pass


def build_state_payload():
    locations = campus.get_all_locations()
    return {
        "db_connected": db_connected,
        "db_message": db_message,
        "node_count": len(locations),
        "edge_count": len(campus.edges),
        "locations": locations,
        "edges": campus.edges,
        "matrix": campus.get_matrix_snapshot(),
        "bst": {
            "inorder": [l["name"] for l in campus.location_bst.inorder()],
            "preorder": [l["name"] for l in campus.location_bst.preorder()],
            "postorder": [l["name"] for l in campus.location_bst.postorder()],
        },
        "history": campus.history_stack.display(),
        "tour": campus.tour_cll.get_tour(),
    }


load_campus_state()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/bootstrap", methods=["GET"])
def api_bootstrap():
    return jsonify(build_state_payload())


@app.route("/api/route", methods=["POST"])
def api_route():
    data = request.get_json(silent=True) or {}
    try:
        start_id = int(data.get("start_id"))
        end_id = int(data.get("end_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please select valid start and destination nodes."}), 400

    mode = str(data.get("mode", "distance")).strip().lower()

    if mode == "hops":
        result = campus.find_fewest_turns(start_id, end_id)
    elif mode == "time":
        result = campus.find_optimal_path(start_id, end_id, mode="time")
    else:
        result = campus.find_optimal_path(start_id, end_id, mode="distance")

    if "error" in result:
        return jsonify(result), 400

    save_history_to_db(result)
    result["history"] = campus.history_stack.display()
    return jsonify(result)


@app.route("/api/history/undo", methods=["POST"])
def api_history_undo():
    popped = campus.history_stack.pop()
    if popped is None:
        return jsonify({"error": "Stack Underflow — no search history left."}), 400

    if db_connected:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            if popped.get("history_id"):
                cursor.execute(
                    "DELETE FROM search_history WHERE history_id = %s",
                    (popped["history_id"],),
                )
            else:
                cursor.execute(
                    "DELETE FROM search_history ORDER BY history_id DESC LIMIT 1"
                )
            conn.commit()
            cursor.close()
            conn.close()
        except Error:
            pass

    return jsonify({
        "popped": popped,
        "history": campus.history_stack.display(),
    })


@app.route("/api/search", methods=["GET"])
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Enter a location name to search."}), 400
    return jsonify(campus.compare_searches(q))


@app.route("/api/tour/next", methods=["POST"])
def api_tour_next():
    data = request.get_json(silent=True) or {}
    current_id = data.get("current_id")
    if current_id is None:
        tour = campus.tour_cll.get_tour()
        next_stop = tour[0] if tour else None
    else:
        next_stop = campus.tour_cll.get_next_stop(int(current_id))

    if not next_stop:
        return jsonify({"error": "No tour stops available."}), 400
    return jsonify({"next_stop": next_stop})


@app.route("/api/locations", methods=["POST"])
def api_add_location():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    zone_code = str(data.get("zone_code", "CUSTOM")).strip() or "CUSTOM"
    category = str(data.get("category", "Facility")).strip() or "Facility"

    try:
        node_id = int(data.get("node_id"))
        x_coord = int(data.get("x_coord", 460))
        y_coord = int(data.get("y_coord", 470))
    except (TypeError, ValueError):
        return jsonify({"error": "Node ID and coordinates must be valid integers."}), 400

    if not name:
        return jsonify({"error": "Location name is required."}), 400
    if node_id < 0 or node_id >= campus.max_nodes:
        return jsonify({"error": f"Node ID must be between 0 and {campus.max_nodes - 1}."}), 400
    if campus.nodes[node_id] is not None:
        return jsonify({"error": f"Node ID {node_id} already exists."}), 400

    connect_to = data.get("connect_to")
    distance_m = int(data.get("distance_m") or 25)
    travel_time_sec = int(data.get("travel_time_sec") or 20)
    corridor_name = str(data.get("corridor_name") or "New Connector").strip()
    is_indoor = bool(data.get("is_indoor", True))

    if db_connected:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO locations (node_id, name, zone_code, category, x_coord, y_coord, floor_level) "
                "VALUES (%s, %s, %s, %s, %s, %s, 1)",
                (node_id, name, zone_code, category, x_coord, y_coord),
            )
            if connect_to not in (None, "", "none"):
                cursor.execute(
                    "INSERT INTO edges (from_node, to_node, distance_m, travel_time_sec, corridor_name, is_indoor) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (node_id, int(connect_to), max(1, distance_m), max(1, travel_time_sec), corridor_name, is_indoor),
                )
            conn.commit()
            cursor.close()
            conn.close()
            load_campus_state()
        except Error as err:
            return jsonify({"error": f"MySQL error: {err.msg}"}), 400
    else:
        campus.add_location(node_id, name, zone_code, category, x_coord, y_coord, 1)
        if connect_to not in (None, "", "none"):
            campus.add_path(node_id, int(connect_to), max(1, distance_m), max(1, travel_time_sec), corridor_name, is_indoor)

    return jsonify(build_state_payload()), 201


@app.route("/api/locations/<int:node_id>", methods=["DELETE"])
def api_delete_location(node_id):
    if node_id < 0 or node_id >= campus.max_nodes or campus.nodes[node_id] is None:
        return jsonify({"error": "Location not found."}), 404

    if db_connected:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM locations WHERE node_id = %s", (node_id,))
            conn.commit()
            cursor.close()
            conn.close()
            load_campus_state()
        except Error as err:
            return jsonify({"error": f"MySQL error: {err.msg}"}), 400
    else:
        campus.remove_location(node_id)
        # Rebuild Circular Tour CLL to stay synced
        from dsa_engine import CampusTourCLL
        new_tour = CampusTourCLL()
        for loc in campus.get_all_locations():
            new_tour.add_last(loc)
        campus.tour_cll = new_tour

    return jsonify(build_state_payload())


if __name__ == "__main__":
    app.run(debug=True, port=5000)