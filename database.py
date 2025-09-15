import sqlite3
import os
import threading
from datetime import datetime

DATABASE_FILE = 'fleet_command.db'
SCHEMA_FILE = 'schema.sql'

# Thread-local storage for per-thread SQLite connections
_thread_local = threading.local()

def get_db_connection():
    """Establishes a connection to the database or returns the existing one for the current thread."""
    if not hasattr(_thread_local, "conn") or _thread_local.conn is None:
        _thread_local.conn = sqlite3.connect(DATABASE_FILE)
        _thread_local.conn.row_factory = sqlite3.Row  # allows column access by name
    return _thread_local.conn

def close_db_connection():
    """Closes the database connection for the current thread."""
    if hasattr(_thread_local, "conn") and _thread_local.conn is not None:
        _thread_local.conn.close()
        _thread_local.conn = None

def create_tables():
    """Executes the schema.sql script to create database tables."""
    conn = get_db_connection()
    try:
        with open(SCHEMA_FILE, 'r') as f:
            schema_script = f.read()
        conn.executescript(schema_script)
        conn.commit()
        print("Database tables created or already exist.")
    except Exception as e:
        print(f"Error creating tables: {e}")
    finally:
        close_db_connection()

# -------------------------------------------------------------------
# Mission Log Helper
# -------------------------------------------------------------------

def log_mission_entry(drone_id: int, entry: str):
    """Adds a new entry to the mission log."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO mission_log (drone_id, timestamp, log_entry) VALUES (?, ?, ?)",
            (drone_id, timestamp, entry)
        )
        conn.commit()
    except Exception as e:
        print(f"Error logging mission entry: {e}")
    finally:
        close_db_connection()

# -------------------------------------------------------------------
# Drone Management
# -------------------------------------------------------------------

def add_drone(call_sign: str, drone_type: str):
    """Adds a new drone to the database."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO drones (call_sign, drone_type, status, mission_status) VALUES (?, ?, ?, ?)",
            (call_sign, drone_type, 'IDLE', 'NOT_STARTED')
        )
        drone_id = cursor.lastrowid
        conn.commit()
        log_mission_entry(drone_id, f"Drone {call_sign} ({drone_type}) commissioned.")
        return drone_id
    except sqlite3.IntegrityError:
        print(f"Error: Drone with call sign '{call_sign}' already exists.")
        return None
    except Exception as e:
        print(f"Error adding drone: {e}")
        return None
    finally:
        close_db_connection()

def delete_drone(drone_id: int) -> bool:
    """Deletes a drone and its logs."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM mission_log WHERE drone_id = ?", (drone_id,))
        cursor.execute("DELETE FROM drones WHERE drone_id = ?", (drone_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error deleting drone {drone_id}: {e}")
        return False
    finally:
        close_db_connection()

def update_drone(drone_object):
    """Updates a drone record from a drone object."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE drones SET 
            call_sign=?, drone_type=?, status=?, current_planet_id=?, cargo=?, 
            mission_total_turns=?, mission_turns_remaining=?, mission_name=?, 
            mission_status=? WHERE drone_id=?""",
            (drone_object.call_sign, drone_object.drone_type, drone_object.status,
             drone_object.current_planet_id, drone_object.cargo,
             drone_object.mission_total_turns, drone_object.mission_turns_remaining,
             drone_object.mission_name, drone_object.mission_status,
             drone_object.drone_id)
        )
        conn.commit()
    except Exception as e:
        print(f"Error updating drone: {e}")
    finally:
        close_db_connection()

def get_all_drones():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drones")
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching all drones: {e}")
        return []
    finally:
        close_db_connection()

def get_drones_by_status(status: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drones WHERE status = ?", (status,))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching drones by status: {e}")
        return []
    finally:
        close_db_connection()

def get_drones_by_mission_status(mission_status: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drones WHERE mission_status = ?", (mission_status,))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching drones by mission status: {e}")
        return []
    finally:
        close_db_connection()

def get_drone_by_mission_name(mission_name: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drones WHERE mission_name = ?", (mission_name,))
        return cursor.fetchone()
    except Exception as e:
        print(f"Error fetching drone by mission name: {e}")
        return None
    finally:
        close_db_connection()

# -------------------------------------------------------------------
# Planet Management
# -------------------------------------------------------------------

def add_planet(name: str, environment: str, resource_level: int):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO planets (name, environment, resource_level) VALUES (?, ?, ?)",
            (name, environment, resource_level)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        print(f"Error: Planet with name '{name}' already exists.")
        return None
    except Exception as e:
        print(f"Error adding planet: {e}")
        return None
    finally:
        close_db_connection()

def delete_planet(planet_id: int) -> bool:
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM drones WHERE current_planet_id = ?", (planet_id,))
        if cursor.fetchone()[0] > 0:
            print(f"Cannot delete planet {planet_id}: drones are deployed there.")
            return False
        cursor.execute("DELETE FROM planets WHERE planet_id = ?", (planet_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error deleting planet: {e}")
        return False
    finally:
        close_db_connection()

def get_all_planets():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM planets")
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching all planets: {e}")
        return []
    finally:
        close_db_connection()

def get_planet_by_id(planet_id: int):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM planets WHERE planet_id = ?", (planet_id,))
        return cursor.fetchone()
    except Exception as e:
        print(f"Error fetching planet by id: {e}")
        return None
    finally:
        close_db_connection()

# -------------------------------------------------------------------
# Mission Management
# -------------------------------------------------------------------

def deploy_drone_to_planet(drone_id: int, planet_id: int, duration_in_minutes: int, mission_name: str) -> bool:
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE drones SET
                status='ACTIVE',
                current_planet_id=?, mission_name=?, mission_total_turns=?,
                mission_turns_remaining=?, mission_status='ACTIVE'
            WHERE drone_id=? AND status='IDLE'""",
            (planet_id, mission_name, duration_in_minutes, duration_in_minutes, drone_id)
        )
        conn.commit()
        if cursor.rowcount > 0:
            log_mission_entry(drone_id, f"Deployed on mission '{mission_name}' to planet {planet_id} for {duration_in_minutes} minutes.")
            return True
        else:
            return False
    except Exception as e:
        print(f"Error deploying drone: {e}")
        return False
    finally:
        close_db_connection()

def get_log_for_drone(drone_id: int):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM mission_log WHERE drone_id = ? ORDER BY timestamp ASC", (drone_id,))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching log for drone: {e}")
        return []
    finally:
        close_db_connection()

def get_all_missions(status_filter: str = 'ALL'):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if status_filter == 'ALL':
            cursor.execute("SELECT * FROM drones WHERE mission_status IS NOT NULL")
        else:
            cursor.execute("SELECT * FROM drones WHERE mission_status = ?", (status_filter,))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error fetching missions: {e}")
        return []
    finally:
        close_db_connection()

def get_mission_log_details(mission_name: str):
    conn = get_db_connection()
    try:
        drone_record = get_drone_by_mission_name(mission_name)
        if not drone_record:
            return []
        drone_id = drone_record['drone_id']
        return get_log_for_drone(drone_id)
    except Exception as e:
        print(f"Error fetching mission log details: {e}")
        return []
    finally:
        close_db_connection()
