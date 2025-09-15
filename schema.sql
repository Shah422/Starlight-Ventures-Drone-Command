CREATE TABLE IF NOT EXISTS planets (
    planet_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    environment TEXT NOT NULL,
    resource_level INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS drones (
    drone_id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_sign TEXT UNIQUE NOT NULL,
    drone_type TEXT NOT NULL, -- 'Mining', 'Science', 'Scout'
    status TEXT NOT NULL,    -- 'IDLE', 'ACTIVE', 'MAINTENANCE'
    current_planet_id INTEGER, -- NULL if at base
    cargo TEXT,                -- What the drone is carrying
    mission_name TEXT,         -- User-defined name for the mission
    mission_total_turns INTEGER, -- Original duration in minutes
    mission_turns_remaining INTEGER, -- How many minutes are left
    mission_status TEXT,       -- 'ACTIVE', 'COMPLETED', 'CANCELLED'
    FOREIGN KEY (current_planet_id) REFERENCES planets(planet_id)
);

CREATE TABLE IF NOT EXISTS mission_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    drone_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    log_entry TEXT NOT NULL,
    FOREIGN KEY (drone_id) REFERENCES drones(drone_id)
);