import time

def linear_search_location(loc_list, target_name):
    """Unsorted array mein Linear Search (comparison count ke sath)."""
    target = target_name.strip().lower()
    k = 0
    n = len(loc_list)
    comparisons = 0
    while k < n:
        comparisons += 1
        if loc_list[k]["name"].lower() == target:
            return k, comparisons
        k = k + 1
    return -1, comparisons


def binary_search_location(sorted_loc_list, target_name):
    """Sorted array mein Binary Search (LOW, HIGH, MID method)."""
    target = target_name.strip().lower()
    low = 0
    high = len(sorted_loc_list) - 1
    comparisons = 0
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        mid_name = sorted_loc_list[mid]["name"].lower()
        if mid_name == target:
            return mid, comparisons
        elif mid_name < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, comparisons

class StackNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class HistoryStack:
    def __init__(self, max_size=20):
        self.top = None
        self.count = 0
        self.max_size = max_size

    def is_empty(self):
        return self.top is None

    def push(self, i):
        """New node ko TOP par insert karta hai (LIFO)."""
        if self.count >= self.max_size:
            # Capacity full ho to sabse purana bottom element hata do
            temp = self.top
            prev = None
            while temp.next is not None:
                prev = temp
                temp = temp.next
            if prev is not None:
                prev.next = None
                self.count -= 1

        new_node = StackNode(i)
        new_node.next = self.top
        self.top = new_node
        self.count += 1

    def pop(self):
        """TOP se latest element remove aur return karta hai."""
        if self.top is None:
            return None  # Stack Underflow
        temp = self.top
        b = temp.data
        self.top = temp.next
        self.count -= 1
        return b

    def display(self):
        """TOP se bottom tak saare items list form mein return karta hai."""
        items = []
        temp = self.top
        while temp is not None:
            items.append(temp.data)
            temp = temp.next
        return items


class DLLNode:
    def __init__(self, data):
        self.data = data
        self.forward_link = None
        self.back_link = None


class RouteDoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.count = 0

    def insert_last(self, data):
        add = DLLNode(data)
        if self.head is None:
            add.back_link = None
            add.forward_link = None
            self.head = add
            self.tail = add
        else:
            add.back_link = self.tail
            add.forward_link = None
            self.tail.forward_link = add
            self.tail = add
        self.count += 1

    def traverse_forward(self):
        """Start -> Destination order (forward_link)."""
        steps = []
        cur = self.head
        while cur is not None:
            steps.append(cur.data)
            cur = cur.forward_link
        return steps

    def traverse_backward(self):
        """Destination -> Start order (back_link)."""
        steps = []
        cur = self.tail
        while cur is not None:
            steps.append(cur.data)
            cur = cur.back_link
        return steps


class CLLNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class CampusTourCLL:
    def __init__(self):
        self.head = None
        self.tail = None
        self.count = 0

    def add_last(self, value):
        add = CLLNode(value)
        if self.head is None:
            add.next = add
            self.head = add
            self.tail = add
        else:
            self.tail.next = add
            self.tail = add
            self.tail.next = self.head
        self.count += 1

    def get_tour(self):
        """Single full loop of campus stops."""
        stops = []
        if self.head is None:
            return stops
        temp = self.head
        while True:
            stops.append(temp.data)
            temp = temp.next
            if temp == self.head:
                break
        return stops

    def get_next_stop(self, current_node_id):
        """Current stop ke baad next stop (last ke baad wapas head)."""
        if self.head is None:
            return None
        temp = self.head
        while True:
            if temp.data["id"] == current_node_id:
                return temp.next.data
            temp = temp.next
            if temp == self.head:
                break
        return self.head.data



class CircularQueue:
    def __init__(self, maxsize=100):
        self.maxsize = maxsize
        self.queue = [None] * maxsize
        self.front = -1
        self.rear = -1
        self.count = 0

    def is_empty(self):
        return self.count == 0

    def enqueue(self, item):
        if self.count == self.maxsize:
            return False  # Overflow
        if self.count == 0:
            self.front = 0
            self.rear = 0
        elif self.rear == self.maxsize - 1:
            self.rear = 0
        else:
            self.rear = self.rear + 1
        self.queue[self.rear] = item
        self.count = self.count + 1
        return True

    def dequeue(self):
        if self.count == 0:
            return None  # Underflow
        item = self.queue[self.front]
        self.queue[self.front] = None
        self.count = self.count - 1
        if self.count == 0:
            self.front = -1
            self.rear = -1
        elif self.front == self.maxsize - 1:
            self.front = 0
        else:
            self.front = self.front + 1
        return item



class PriorityQueue:
    """
    Manual Array-based Priority Queue (no heapq).
    Rule: Chhoti priority value (km distance / kam time) pehle dequeue hogi.
    Equal priority par jo pehle enqueue hua (FIFO order) woh pehle niklega.
    """
    def __init__(self, maxsize=500):
        self.maxsize = maxsize
        self.items = []
        self.count = 0
        self.order_counter = 0

    def is_empty(self):
        return self.count == 0

    def enqueue(self, item, priority):
        if self.count >= self.maxsize:
            return False  # Overflow
        entry = {
            "item": item,
            "priority": priority,
            "order": self.order_counter,
        }
        self.items.append(entry)
        self.order_counter += 1
        self.count += 1
        return True

    def dequeue(self):
        if self.count == 0:
            return None  # Underflow
        best_idx = 0
        i = 1
        while i < self.count:
            curr = self.items[i]
            best = self.items[best_idx]
            if curr["priority"] < best["priority"]:
                best_idx = i
            elif curr["priority"] == best["priority"] and curr["order"] < best["order"]:
                best_idx = i
            i += 1
        selected = self.items[best_idx]
        # Shift elements left (Lecture 03 Array Deletion style)
        j = best_idx
        while j < self.count - 1:
            self.items[j] = self.items[j + 1]
            j += 1
        self.items.pop()
        self.count -= 1
        return selected["item"], selected["priority"]



class BSTNode:
    def __init__(self, key, data):
        self.key = key
        self.data = data
        self.left = None
        self.right = None


class LocationBST:
    def __init__(self):
        self.root = None

    def insert(self, key, data):
        """BST Insertion (name ke lowercase key se sorted order)."""
        key = key.strip().lower()
        new_node = BSTNode(key, data)
        if self.root is None:
            self.root = new_node
            return

        cur = self.root
        while True:
            if key == cur.key:
                cur.data = data
                return
            elif key < cur.key:
                if cur.left is None:
                    cur.left = new_node
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = new_node
                    return
                cur = cur.right

    def search(self, key):
        """BST Searching (root se left/right move karke)."""
        key = key.strip().lower()
        cur = self.root
        steps = 0
        while cur is not None:
            steps += 1
            if key == cur.key:
                return cur.data, steps
            elif key < cur.key:
                cur = cur.left
            else:
                cur = cur.right
        return None, steps

    def delete(self, key):
        """BST Deletion: Case 1 (leaf), Case 2 (1 child), Case 3 (2 children)."""
        key = key.strip().lower()
        self.root, deleted = self._delete_rec(self.root, key)
        return deleted

    def _delete_rec(self, node, key):
        if node is None:
            return None, False

        if key < node.key:
            node.left, deleted = self._delete_rec(node.left, key)
            return node, deleted
        elif key > node.key:
            node.right, deleted = self._delete_rec(node.right, key)
            return node, deleted
        else:
            # Case 1: Leaf node (no child)
            if node.left is None and node.right is None:
                return None, True
            # Case 2: One child
            if node.left is None:
                return node.right, True
            if node.right is None:
                return node.left, True
            # Case 3: Two children (replace with leftmost node of right subtree)
            successor = node.right
            while successor.left is not None:
                successor = successor.left
            node.key = successor.key
            node.data = successor.data
            node.right, _ = self._delete_rec(node.right, successor.key)
            return node, True

    def inorder(self):
        """L N R -> Alphabetical sorted list of campus locations."""
        result = []
        self._inorder_rec(self.root, result)
        return result

    def _inorder_rec(self, node, result):
        if node is not None:
            self._inorder_rec(node.left, result)
            result.append(node.data)
            self._inorder_rec(node.right, result)

    def preorder(self):
        """N L R Traversal."""
        result = []
        self._preorder_rec(self.root, result)
        return result

    def _preorder_rec(self, node, result):
        if node is not None:
            result.append(node.data)
            self._preorder_rec(node.left, result)
            self._preorder_rec(node.right, result)

    def postorder(self):
        """L R N Traversal."""
        result = []
        self._postorder_rec(self.root, result)
        return result

    def _postorder_rec(self, node, result):
        if node is not None:
            self._postorder_rec(node.left, result)
            self._postorder_rec(node.right, result)
            result.append(node.data)


class CampusNavigator:
    """
    2D Arrays (Lecture 03) store campus distances, times & corridor info.
    Routes use Priority Queue (Lecture 09) & Circular Queue (Lecture 09).
    History uses Linked List Stack (Lecture 07).
    Turn-by-turn directions use Doubly Linked List (Lecture 05).
    Directory indexing/sorting uses BST (Lecture 10).
    Guided tour uses Circular Linked List (Lecture 06).
    """

    def __init__(self, max_nodes=50):
        self.max_nodes = max_nodes
        self.nodes = [None] * max_nodes  # 1D Array of locations

        # 2D Arrays (Matrices) — 0 means no direct walkway
        self.distance_matrix = [[0] * max_nodes for _ in range(max_nodes)]
        self.time_matrix = [[0] * max_nodes for _ in range(max_nodes)]
        self.corridor_matrix = [[""] * max_nodes for _ in range(max_nodes)]
        self.indoor_matrix = [[True] * max_nodes for _ in range(max_nodes)]

        self.edges = []  # Unique undirected edges for SVG rendering
        self.location_bst = LocationBST()
        self.history_stack = HistoryStack(max_size=20)
        self.tour_cll = CampusTourCLL()

    def add_location(self, node_id, name, zone_code="COMMON", category="Facility",
                     x_coord=0, y_coord=0, floor_level=1):
        if node_id < 0 or node_id >= self.max_nodes:
            raise ValueError(f"node_id must be between 0 and {self.max_nodes - 1}")
        loc = {
            "id": node_id,
            "name": name,
            "zone_code": zone_code,
            "category": category,
            "x": x_coord,
            "y": y_coord,
            "floor": floor_level,
        }
        self.nodes[node_id] = loc
        self.location_bst.insert(name, loc)
        self.tour_cll.add_last(loc)

    def remove_location(self, node_id):
        """Node ko array, 2D matrices aur BST se delete karta hai."""
        if node_id < 0 or node_id >= self.max_nodes or self.nodes[node_id] is None:
            return False
        name = self.nodes[node_id]["name"]
        self.nodes[node_id] = None
        for i in range(self.max_nodes):
            self.distance_matrix[node_id][i] = 0
            self.distance_matrix[i][node_id] = 0
            self.time_matrix[node_id][i] = 0
            self.time_matrix[i][node_id] = 0
            self.corridor_matrix[node_id][i] = ""
            self.corridor_matrix[i][node_id] = ""
        self.edges = [e for e in self.edges if e["from"] != node_id and e["to"] != node_id]
        self.location_bst.delete(name)
        return True

    def add_path(self, from_node, to_node, distance_m, travel_time_sec,
                 corridor_name="Walkway", is_indoor=True):
        if from_node == to_node:
            return
        if self.nodes[from_node] is None or self.nodes[to_node] is None:
            return

        # Fill both sides of 2D Matrix (bidirectional walkways)
        self.distance_matrix[from_node][to_node] = distance_m
        self.distance_matrix[to_node][from_node] = distance_m
        self.time_matrix[from_node][to_node] = travel_time_sec
        self.time_matrix[to_node][from_node] = travel_time_sec
        self.corridor_matrix[from_node][to_node] = corridor_name
        self.corridor_matrix[to_node][from_node] = corridor_name
        self.indoor_matrix[from_node][to_node] = bool(is_indoor)
        self.indoor_matrix[to_node][from_node] = bool(is_indoor)

        self.edges.append({
            "from": from_node,
            "to": to_node,
            "distance_m": distance_m,
            "travel_time_sec": travel_time_sec,
            "corridor": corridor_name,
            "is_indoor": bool(is_indoor),
        })

    def get_all_locations(self):
        result = []
        for loc in self.nodes:
            if loc is not None:
                result.append(loc)
        return result

    def _reconstruct_path_with_stack(self, prev, end_id):
        """Lecture 07 Stack (LIFO) se path reverse karke Start -> End order."""
        rev_stack = HistoryStack(max_size=self.max_nodes)
        curr = end_id
        while curr != -1:
            rev_stack.push(curr)
            curr = prev[curr]

        path = []
        while not rev_stack.is_empty():
            path.append(rev_stack.pop())
        return path

    def _build_result(self, path, visited_order, exec_time_ms, algorithm_label, data_structures_used):
        """Doubly Linked List (Lecture 05) mein forward/backward steps build karta hai."""
        total_distance = 0
        total_time = 0
        route_dll = RouteDoublyLinkedList()

        start_loc = self.nodes[path[0]]
        route_dll.insert_last(f"Start at {start_loc['name']} ({start_loc['zone_code']}).")

        if len(path) == 1:
            route_dll.insert_last(f"You are already at {start_loc['name']}.")
        else:
            for i in range(len(path) - 1):
                u = path[i]
                v = path[i + 1]
                dist_m = self.distance_matrix[u][v]
                sec = self.time_matrix[u][v]
                corridor = self.corridor_matrix[u][v]
                env_tag = "Indoor" if self.indoor_matrix[u][v] else "Outdoor"
                total_distance += dist_m
                total_time += sec
                route_dll.insert_last(
                    f"Walk via {corridor} ({env_tag}) to {self.nodes[v]['name']} — "
                    f"{dist_m}m (~{sec}s)."
                )
            end_loc = self.nodes[path[-1]]
            route_dll.insert_last(f"Arrive at {end_loc['name']}.")

        total_nodes = len(self.get_all_locations())
        result = {
            "algorithm": algorithm_label,
            "data_structures": data_structures_used,
            "path": path,
            "path_names": [self.nodes[n]["name"] for n in path],
            "total_distance_m": total_distance,
            "total_time_sec": total_time,
            "hops": max(0, len(path) - 1),
            "visited_order": visited_order,
            "visited_count": len(visited_order),
            "total_nodes": total_nodes,
            "exec_time_ms": round(exec_time_ms, 4),
            "steps_forward": route_dll.traverse_forward(),
            "steps_backward": route_dll.traverse_backward(),
        }

        # Search history stack mein push karo (Lecture 07)
        self.history_stack.push({
            "from_id": path[0],
            "to_id": path[-1],
            "from_name": self.nodes[path[0]]["name"],
            "to_name": self.nodes[path[-1]]["name"],
            "mode": algorithm_label,
            "distance_m": total_distance,
            "time_sec": total_time,
            "hops": max(0, len(path) - 1),
        })
        return result

    def find_optimal_path(self, start_id, end_id, mode="distance"):
        """
        Shortest Distance ya Fastest Time using:
        - 2D Matrix (Lecture 03)
        - Manual Priority Queue (Lecture 09)
        - Stack for path reversal (Lecture 07)
        - Doubly Linked List for steps (Lecture 05)
        """
        if (start_id < 0 or start_id >= self.max_nodes or self.nodes[start_id] is None or
                end_id < 0 or end_id >= self.max_nodes or self.nodes[end_id] is None):
            return {"error": "Invalid start or destination location."}

        if mode == "time":
            matrix = self.time_matrix
            label = "Fastest Route (Priority Queue)"
        else:
            matrix = self.distance_matrix
            label = "Shortest Path (Priority Queue)"

        start_clock = time.perf_counter()

        INF = 999999
        cost = [INF] * self.max_nodes
        visited = [False] * self.max_nodes
        prev = [-1] * self.max_nodes
        visited_order = []

        cost[start_id] = 0
        pq = PriorityQueue(maxsize=self.max_nodes * 10)
        pq.enqueue(start_id, 0)

        while not pq.is_empty():
            current_node, current_cost = pq.dequeue()
            if visited[current_node]:
                continue
            visited[current_node] = True
            visited_order.append(current_node)

            if current_node == end_id:
                break

            for neighbor in range(self.max_nodes):
                if self.nodes[neighbor] is None or visited[neighbor]:
                    continue
                edge_weight = matrix[current_node][neighbor]
                if edge_weight > 0:
                    new_cost = current_cost + edge_weight
                    if new_cost < cost[neighbor]:
                        cost[neighbor] = new_cost
                        prev[neighbor] = current_node
                        pq.enqueue(neighbor, new_cost)

        exec_time_ms = (time.perf_counter() - start_clock) * 1000

        if not visited[end_id]:
            return {"error": "No walkable path found between selected locations."}

        path = self._reconstruct_path_with_stack(prev, end_id)
        return self._build_result(
            path,
            visited_order,
            exec_time_ms,
            label,
            "2D Array + Priority Queue + Stack + Doubly Linked List",
        )

    def find_fewest_turns(self, start_id, end_id):
        """
        Minimum stops/turns route using:
        - 2D Matrix (Lecture 03)
        - Circular Queue (Lecture 09)
        - Stack for path reversal (Lecture 07)
        - Doubly Linked List for steps (Lecture 05)
        """
        if (start_id < 0 or start_id >= self.max_nodes or self.nodes[start_id] is None or
                end_id < 0 or end_id >= self.max_nodes or self.nodes[end_id] is None):
            return {"error": "Invalid start or destination location."}

        start_clock = time.perf_counter()

        visited = [False] * self.max_nodes
        prev = [-1] * self.max_nodes
        visited_order = []

        q = CircularQueue(maxsize=self.max_nodes * 2)
        q.enqueue(start_id)
        visited[start_id] = True
        visited_order.append(start_id)

        found = (start_id == end_id)
        while not q.is_empty() and not found:
            current = q.dequeue()
            for neighbor in range(self.max_nodes):
                if self.nodes[neighbor] is None or visited[neighbor]:
                    continue
                if self.distance_matrix[current][neighbor] > 0:
                    visited[neighbor] = True
                    visited_order.append(neighbor)
                    prev[neighbor] = current
                    if neighbor == end_id:
                        found = True
                        break
                    q.enqueue(neighbor)

        exec_time_ms = (time.perf_counter() - start_clock) * 1000

        if not found:
            return {"error": "No walkable path found between selected locations."}

        path = self._reconstruct_path_with_stack(prev, end_id)
        return self._build_result(
            path,
            visited_order,
            exec_time_ms,
            "Fewest Turns (Circular Queue)",
            "2D Array + Circular Queue + Stack + Doubly Linked List",
        )

    def compare_searches(self, target_name):
        """Lecture 03 (Linear vs Binary Search) + Lecture 10 (BST Search) comparison."""
        unsorted_list = self.get_all_locations()
        sorted_list = self.location_bst.inorder()  # Inorder traversal = sorted array!

        lin_idx, lin_steps = linear_search_location(unsorted_list, target_name)
        bin_idx, bin_steps = binary_search_location(sorted_list, target_name)
        bst_data, bst_steps = self.location_bst.search(target_name)

        return {
            "query": target_name,
            "found": bst_data is not None,
            "location": bst_data,
            "linear_search_steps": lin_steps,
            "binary_search_steps": bin_steps,
            "bst_search_steps": bst_steps,
        }

    def get_matrix_snapshot(self):
        """Active nodes ke liye readable 2D Distance Matrix (UI tab ke liye)."""
        active = self.get_all_locations()
        rows = []
        for u in active:
            row_vals = [self.distance_matrix[u["id"]][v["id"]] for v in active]
            rows.append({"id": u["id"], "name": u["name"], "values": row_vals})
        return {
            "headers": [u["name"] for u in active],
            "ids": [u["id"] for u in active],
            "rows": rows,
        }


def build_demo_campus():
    """Packet Tracer map ke exact 10 nodes aur 16 paths."""
    nav = CampusNavigator(max_nodes=50)
    nodes = [
        (0, "Main Gate & Security",    "ENTRY",   "Entrance",  360, 515, 1),
        (1, "Guest Wi-Fi Lobby",       "VLAN 60", "Lobby",     360, 425, 1),
        (2, "Admin & Finance",         "VLAN 30", "Admin",     360, 275, 1),
        (3, "Faculty Offices",         "VLAN 20", "Faculty",   360, 105, 1),
        (4, "Lab 1",                   "VLAN 10", "Lab",       125, 130, 1),
        (5, "Lab 2",                   "VLAN 10", "Lab",       125, 290, 1),
        (6, "Student Center",          "VLAN 10", "Student",   215, 340, 1),
        (7, "Smart Garden & Solar",    "VLAN 50", "Outdoor",   615, 110, 1),
        (8, "Server Room / IT Core",   "VLAN 40", "Tech Core", 615, 275, 1),
        (9, "Cloud Data Center / ISP", "ISP",     "External",  810, 275, 1),
    ]
    for n in nodes:
        nav.add_location(*n)

    edges = [
        (0, 1, 20, 16, "Main Entry Walkway",       True),
        (1, 2, 42, 40, "Central Lobby Hall",       True),
        (1, 6, 35, 29, "West Student Corridor",    True),
        (1, 8, 95, 66, "East Outer Bypass Hall",   True),
        (2, 3, 32, 26, "Core Router Central Hall", True),
        (2, 6, 36, 31, "Admin-Student Connector",  True),
        (2, 8, 48, 45, "Core IT Corridor",         True),
        (3, 4, 52, 42, "North Academic Wing",      True),
        (3, 7, 40, 31, "Garden Terrace Door",      False),
        (4, 5, 18, 15, "Lab Internal Aisle",       True),
        (4, 6, 30, 25, "Lab 1 East Stairs",        True),
        (5, 6, 16, 14, "Lab 2 Student Walkway",    True),
        (5, 2, 50, 40, "Lower Lab-Admin Passage",  True),
        (7, 8, 34, 28, "Solar-Server Link Path",   False),
        (7, 9, 62, 50, "Outdoor Service Walkway",  False),
        (8, 9, 28, 22, "ISP Fiber Bridge",         True),
    ]
    for e in edges:
        nav.add_path(*e)
    return nav


if __name__ == "__main__":
    campus = build_demo_campus()

    print("=== ROUTE COMPARISONS (Main Gate -> Server Room) ===")
    for res in [
        campus.find_optimal_path(0, 8, mode="distance"),
        campus.find_fewest_turns(0, 8),
        campus.find_optimal_path(0, 8, mode="time"),
    ]:
        print(f"\n[{res['algorithm']}] {' -> '.join(res['path_names'])}")
        print(f"  Distance: {res['total_distance_m']}m | ETA: {res['total_time_sec']}s | Hops: {res['hops']}")
        print(f"  Visited Order: {res['visited_order']} | Exec Time: {res['exec_time_ms']} ms")
        print(f"  Steps Forward (DLL): {len(res['steps_forward'])} | Reverse Check: {res['steps_backward'][0]}")

    print("\n=== SEARCH COMPARISON (Lecture 03 & Lecture 10) ===")
    print(campus.compare_searches("Server Room / IT Core"))

    print("\n=== BST INORDER SORTED DIRECTORY (Lecture 10) ===")
    print([loc["name"] for loc in campus.location_bst.inorder()])

    print("\n=== SEARCH HISTORY STACK - LIFO (Lecture 07) ===")
    for h in campus.history_stack.display():
        print(f"  {h['mode']}: {h['from_name']} -> {h['to_name']} ({h['distance_m']}m)")

    print("\n=== CIRCULAR TOUR NEXT AFTER ISP (Lecture 06) ===")
    print("  Next stop:", campus.tour_cll.get_next_stop(9)["name"])