CREATE DATABASE IF NOT EXISTS campus_nav_db;
USE campus_nav_db;

-- 1. Campus Locations (Graph Vertices / Nodes)
CREATE TABLE IF NOT EXISTS locations (
    node_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    zone_code VARCHAR(20) NOT NULL DEFAULT 'COMMON',
    category VARCHAR(40) NOT NULL DEFAULT 'Facility',
    x_coord INT NOT NULL,
    y_coord INT NOT NULL,
    floor_level INT NOT NULL DEFAULT 1,
    CONSTRAINT chk_coords CHECK (x_coord >= 0 AND y_coord >= 0)
);

-- 2. Walkable Paths (Graph Weighted Edges)
CREATE TABLE IF NOT EXISTS edges (
    edge_id INT AUTO_INCREMENT PRIMARY KEY,
    from_node INT NOT NULL,
    to_node INT NOT NULL,
    distance_m INT NOT NULL,
    travel_time_sec INT NOT NULL,
    corridor_name VARCHAR(80) NOT NULL,
    is_indoor BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_dist_pos CHECK (distance_m > 0),
    CONSTRAINT chk_time_pos CHECK (travel_time_sec > 0),
    UNIQUE KEY uq_edge (from_node, to_node),
    FOREIGN KEY (from_node) REFERENCES locations(node_id) ON DELETE CASCADE,
    FOREIGN KEY (to_node) REFERENCES locations(node_id) ON DELETE CASCADE
);

-- 3. Navigation Search History (Synced with Python Stack)
CREATE TABLE IF NOT EXISTS search_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    start_node INT NOT NULL,
    end_node INT NOT NULL,
    algorithm_used VARCHAR(20) NOT NULL DEFAULT 'dijkstra',
    total_distance_m INT NOT NULL,
    total_time_sec INT NOT NULL,
    hops_count INT NOT NULL,
    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (start_node) REFERENCES locations(node_id) ON DELETE CASCADE,
    FOREIGN KEY (end_node) REFERENCES locations(node_id) ON DELETE CASCADE
);

-- Insert 10 Campus Nodes (from Packet Tracer topology)
INSERT IGNORE INTO locations (node_id, name, zone_code, category, x_coord, y_coord, floor_level) VALUES
(0, 'Main Gate & Security',    'ENTRY',   'Entrance',  360, 515, 1),
(1, 'Guest Wi-Fi Lobby',       'VLAN 60', 'Lobby',     360, 425, 1),
(2, 'Admin & Finance',         'VLAN 30', 'Admin',     360, 275, 1),
(3, 'Faculty Offices',         'VLAN 20', 'Faculty',   360, 105, 1),
(4, 'Lab 1',                   'VLAN 10', 'Lab',       125, 130, 1),
(5, 'Lab 2',                   'VLAN 10', 'Lab',       125, 290, 1),
(6, 'Student Center',          'VLAN 10', 'Student',   215, 340, 1),
(7, 'Smart Garden & Solar',    'VLAN 50', 'Outdoor',   615, 110, 1),
(8, 'Server Room / IT Core',   'VLAN 40', 'Tech Core', 615, 275, 1),
(9, 'Cloud Data Center / ISP', 'ISP',     'External',  810, 275, 1);

-- Insert 16 Bidirectional Campus Paths
INSERT IGNORE INTO edges (from_node, to_node, distance_m, travel_time_sec, corridor_name, is_indoor) VALUES
(0, 1, 20, 16, 'Main Entry Walkway',       TRUE),
(1, 2, 42, 40, 'Central Lobby Hall',       TRUE),
(1, 6, 35, 29, 'West Student Corridor',    TRUE),
(1, 8, 95, 66, 'East Outer Bypass Hall',   TRUE),
(2, 3, 32, 26, 'Core Router Central Hall', TRUE),
(2, 6, 36, 31, 'Admin-Student Connector',  TRUE),
(2, 8, 48, 45, 'Core IT Corridor',         TRUE),
(3, 4, 52, 42, 'North Academic Wing',      TRUE),
(3, 7, 40, 31, 'Garden Terrace Door',      FALSE),
(4, 5, 18, 15, 'Lab Internal Aisle',       TRUE),
(4, 6, 30, 25, 'Lab 1 East Stairs',        TRUE),
(5, 6, 16, 14, 'Lab 2 Student Walkway',    TRUE),
(5, 2, 50, 40, 'Lower Lab-Admin Passage',  TRUE),
(7, 8, 34, 28, 'Solar-Server Link Path',   FALSE),
(7, 9, 62, 50, 'Outdoor Service Walkway',  FALSE),
(8, 9, 28, 22, 'ISP Fiber Bridge',         TRUE);