import time
import threading
import database
import models
import mission_control
import sys # Import sys for graceful exit

def display_main_menu():
    """Displays the main menu options to the user."""
    print("\n=== Starlight Ventures Drone Command ===")
    print("1. Fleet Management")
    print("2. Planet Database")
    print("3. Deploy Drone on Mission")
    print("4. View All Missions")
    print("5. View Mission Log")
    print("6. Cancel Mission")
    print("7. Exit")
    print("========================================")

def fleet_management_menu():
    """Handles fleet management operations (add, view, delete drones)."""
    while True:
        print("\n--- Fleet Management ---")
        print("1. Add New Drone")
        print("2. View All Drones")
        print("3. Delete Drone")
        print("4. Back to Main Menu")
        choice = input("Enter your choice: ").strip()

        if choice == '1':
            call_sign = input("Enter drone call sign (e.g., M-01): ").strip()
            drone_type = input("Enter drone type (Mining, Science, Scout): ").strip().capitalize()
            if drone_type not in ['Mining', 'Science', 'Scout']:
                print("Invalid drone type. Please choose 'Mining', 'Science', or 'Scout'.")
                continue
            try:
                database.add_drone(call_sign, drone_type)
                print(f"Drone {call_sign} ({drone_type}) added successfully.")
            except Exception as e:
                print(f"Error adding drone: {e}")
        elif choice == '2':
            drones = database.get_all_drones()
            if not drones:
                print("No drones available in the fleet.")
                continue
            print("\n--- Current Fleet ---")
            for drone in drones:
                # Assuming drone is a tuple (drone_id, call_sign, drone_type, status, ...)
                print(f"ID: {drone[0]}, Call Sign: {drone[1]}, Type: {drone[2]}, Status: {drone[3]}, Mission: {drone[5] if drone[5] else 'N/A'}")
        elif choice == '3':
            drone_id_str = input("Enter the ID of the drone to delete: ").strip()
            try:
                drone_id = int(drone_id_str)
                # Check if drone exists and is IDLE before deleting
                drone = database.get_drone_by_id(drone_id)
                if not drone:
                    print("Drone not found.")
                    continue
                if drone[3] != 'IDLE': # Assuming status is at index 3
                    print(f"Cannot delete drone {drone[1]} (ID: {drone[0]}) as it is {drone[3]}. Only IDLE drones can be deleted.")
                    continue

                database.delete_drone(drone_id)
                print(f"Drone ID {drone_id} deleted successfully.")
            except ValueError:
                print("Invalid drone ID. Please enter a number.")
            except Exception as e:
                print(f"Error deleting drone: {e}")
        elif choice == '4':
            break
        else:
            print("Invalid choice. Please try again.")

def planet_database_menu():
    """Handles planet database operations (add, view, delete planets)."""
    while True:
        print("\n--- Planet Database ---")
        print("1. Add New Planet")
        print("2. View All Planets")
        print("3. Delete Planet")
        print("4. Back to Main Menu")
        choice = input("Enter your choice: ").strip()

        if choice == '1':
            name = input("Enter planet name (e.g., Xylos-7): ").strip()
            environment = input("Enter environment (e.g., Volcanic, Icy, Lush): ").strip()
            resource_level_str = input("Enter resource level (an integer, e.g., 1-10): ").strip()
            try:
                resource_level = int(resource_level_str)
                database.add_planet(name, environment, resource_level)
                print(f"Planet {name} added successfully.")
            except ValueError:
                print("Invalid resource level. Please enter an integer.")
            except Exception as e:
                print(f"Error adding planet: {e}")
        elif choice == '2':
            planets = database.get_all_planets()
            if not planets:
                print("No planets in the database.")
                continue
            print("\n--- Known Planets ---")
            for planet in planets:
                # Assuming planet is a tuple (planet_id, name, environment, resource_level)
                print(f"ID: {planet[0]}, Name: {planet[1]}, Environment: {planet[2]}, Resources: {planet[3]}")
        elif choice == '3':
            planet_id_str = input("Enter the ID of the planet to delete: ").strip()
            try:
                planet_id = int(planet_id_str)
                # Check if any drones are currently on this planet
                drones_on_planet = database.get_drones_by_planet_id(planet_id)
                if drones_on_planet:
                    print(f"Cannot delete planet ID {planet_id}. There are drones currently deployed on it.")
                    for drone in drones_on_planet:
                        print(f" - Drone {drone[1]} (ID: {drone[0]})")
                    continue

                database.delete_planet(planet_id)
                print(f"Planet ID {planet_id} deleted successfully.")
            except ValueError:
                print("Invalid planet ID. Please enter a number.")
            except Exception as e:
                print(f"Error deleting planet: {e}")
        elif choice == '4':
            break
        else:
            print("Invalid choice. Please try again.")

def deploy_drone_on_mission():
    """Guides the user through deploying an IDLE drone to a planet for a mission."""
    print("\n--- Deploy Drone on Mission ---")
    
    idle_drones = database.get_drones_by_status('IDLE')
    if not idle_drones:
        print("No idle drones available for deployment.")
        return

    print("\nAvailable IDLE Drones:")
    for drone in idle_drones:
        print(f"ID: {drone[0]}, Call Sign: {drone[1]}, Type: {drone[2]}")

    drone_id_str = input("Enter the ID of the drone to deploy: ").strip()
    try:
        drone_id = int(drone_id_str)
        # Validate drone_id is for an IDLE drone
        selected_drone = next((d for d in idle_drones if d[0] == drone_id), None)
        if not selected_drone:
            print("Invalid drone ID or drone is not IDLE.")
            return
    except ValueError:
        print("Invalid drone ID. Please enter a number.")
        return

    planets = database.get_all_planets()
    if not planets:
        print("No planets available for missions. Please add planets first.")
        return

    print("\nAvailable Planets:")
    for planet in planets:
        print(f"ID: {planet[0]}, Name: {planet[1]}, Environment: {planet[2]}, Resources: {planet[3]}")

    planet_id_str = input("Enter the ID of the planet for the mission: ").strip()
    try:
        planet_id = int(planet_id_str)
        # Validate planet_id exists
        selected_planet = next((p for p in planets if p[0] == planet_id), None)
        if not selected_planet:
            print("Invalid planet ID.")
            return
    except ValueError:
        print("Invalid planet ID. Please enter a number.")
        return

    mission_name = input("Enter a name for this mission: ").strip()
    if not mission_name:
        print("Mission name cannot be empty.")
        return

    duration_str = input("Enter mission duration in minutes (integer): ").strip()
    try:
        duration_in_minutes = int(duration_str)
        if duration_in_minutes <= 0:
            print("Mission duration must be a positive integer.")
            return
    except ValueError:
        print("Invalid duration. Please enter a number.")
        return

    try:
        database.deploy_drone_to_planet(drone_id, planet_id, duration_in_minutes, mission_name)
        print(f"Drone {selected_drone[1]} deployed to {selected_planet[1]} for mission '{mission_name}' for {duration_in_minutes} minutes.")
    except Exception as e:
        print(f"Error deploying drone: {e}")


def view_all_missions():
    """Displays missions filtered by status."""
    while True:
        print("\n--- View All Missions ---")
        print("Filter by status:")
        print("1. Active")
        print("2. Completed")
        print("3. Cancelled")
        print("4. All")
        print("5. Back to Main Menu")
        choice = input("Enter your choice: ").strip()

        status_map = {
            '1': 'ACTIVE',
            '2': 'COMPLETED',
            '3': 'CANCELLED',
            '4': None # For 'All' missions
        }

        if choice == '5':
            break

        selected_status = status_map.get(choice)
        if selected_status is None and choice != '4':
            print("Invalid choice. Please try again.")
            continue

        if selected_status:
            missions = database.get_drones_by_mission_status(selected_status)
            print(f"\n--- {selected_status.capitalize()} Missions ---")
        else: # choice == '4'
            # Get all drones that have been on a mission, regardless of current status
            missions = database.get_drones_with_mission_info()
            print("\n--- All Missions (Active, Completed, Cancelled) ---")

        if not missions:
            print(f"No {selected_status if selected_status else 'recorded'} missions found.")
            continue

        for mission in missions:
            # Assuming mission structure like (drone_id, call_sign, drone_type, status, current_planet_id, cargo,
            # mission_total_turns, mission_turns_remaining, mission_name, mission_status, planet_name, planet_environment)
            # Adjust indices based on actual query result in database.py
            planet_name = mission[10] if len(mission) > 10 and mission[10] else "N/A"
            print(f"Drone: {mission[1]} (ID: {mission[0]}, Type: {mission[2]})")
            print(f"  Mission: '{mission[8]}' on Planet: {planet_name}")
            print(f"  Status: {mission[9]}, Drone Status: {mission[3]}")
            if mission[9] == 'ACTIVE':
                 print(f"  Remaining: {mission[7]} minutes (Total: {mission[6]} minutes)")
            print("-" * 30)

def view_mission_log():
    """Displays detailed log history for a specific drone/mission."""
    while True:
        print("\n--- View Mission Log ---")
        print("1. View Logs for a Specific Drone")
        print("2. View All Log Entries (Recent First)")
        print("3. Back to Main Menu")
        choice = input("Enter your choice: ").strip()

        if choice == '1':
            drone_id_str = input("Enter the ID of the drone to view logs for: ").strip()
            try:
                drone_id = int(drone_id_str)
                logs = database.get_log_for_drone(drone_id)
                if not logs:
                    print(f"No log entries found for Drone ID {drone_id}.")
                    continue
                print(f"\n--- Log for Drone ID {drone_id} ---")
                for log_entry in logs:
                    print(f"[{log_entry[2]}] {log_entry[3]}") # timestamp, log_entry
            except ValueError:
                print("Invalid drone ID. Please enter a number.")
            except Exception as e:
                print(f"Error fetching logs: {e}")
        elif choice == '2':
            all_logs = database.get_all_mission_logs() # You might need to add this function to database.py
            if not all_logs:
                print("No mission log entries found.")
                continue
            print("\n--- All Mission Log Entries (Recent First) ---")
            for log_entry in all_logs:
                 print(f"[{log_entry[2]}] Drone ID {log_entry[1]}: {log_entry[3]}") # timestamp, drone_id, log_entry
        elif choice == '3':
            break
        else:
            print("Invalid choice. Please try again.")


def cancel_mission():
    """Allows the user to abort an active mission."""
    print("\n--- Cancel Mission ---")
    active_missions = database.get_drones_by_mission_status('ACTIVE')
    if not active_missions:
        print("No active missions to cancel.")
        return

    print("\nActive Missions:")
    for mission in active_missions:
        # Assuming mission structure like (drone_id, call_sign, drone_type, status, current_planet_id, cargo,
        # mission_total_turns, mission_turns_remaining, mission_name, mission_status, planet_name, planet_environment)
        # Adjust indices based on actual query result in database.py
        planet_name = mission[10] if len(mission) > 10 and mission[10] else "N/A"
        print(f"Drone ID: {mission[0]}, Call Sign: {mission[1]}, Mission: '{mission[8]}' on {planet_name}")

    drone_id_str = input("Enter the ID of the drone whose mission you want to cancel: ").strip()
    try:
        drone_id = int(drone_id_str)
        drone_record = database.get_drone_by_id(drone_id)
        if not drone_record:
            print("Drone not found.")
            return

        # Ensure the drone is actually on an active mission
        if drone_record[9] != 'ACTIVE': # mission_status
            print(f"Drone ID {drone_id} is not on an active mission. Its mission status is '{drone_record[9]}'.")
            return

        # Create a temporary Drone object to use the abort_mission method
        # We need enough info to initialize a Drone object
        # The `get_drone_object` helper function would be ideal here if it were implemented.
        # For now, we'll construct a basic Drone object for the abort method.
        # This part assumes a simplified Drone object can be created or that the abort logic
        # can be directly called in database.py
        try:
            # Attempt to create a drone object from the record
            # This would ideally use the get_drone_object helper from models.py
            drone_obj = models.get_drone_object(drone_record) # Assuming this function exists and works
            drone_obj.abort_mission()
            print(f"Mission for Drone ID {drone_id} ('{drone_record[8]}') has been cancelled.")
        except AttributeError:
            # Fallback if get_drone_object is not fully implemented or returns basic tuple
            print("Cannot directly call abort_mission. Attempting to update via database.")
            database.cancel_drone_mission(drone_id) # You'll need to add this to database.py
            print(f"Mission for Drone ID {drone_id} ('{drone_record[8]}') has been cancelled via direct database update.")

    except ValueError:
        print("Invalid drone ID. Please enter a number.")
    except Exception as e:
        print(f"Error cancelling mission: {e}")


def main():
    """Main function to run the Starlight Ventures Drone Command application."""
    database.create_tables()
    print("Initializing Starlight Ventures Drone Command...")

    # Start the simulation loop in a background thread
    mission_control.simulation_running = True
    simulation_thread = threading.Thread(target=mission_control.simulation_loop, daemon=True)
    simulation_thread.start()
    print("Simulation started in the background.")

    try:
        while True:
            display_main_menu()
            choice = input("Enter your choice: ").strip()

            if choice == '1':
                fleet_management_menu()
            elif choice == '2':
                planet_database_menu()
            elif choice == '3':
                deploy_drone_on_mission()
            elif choice == '4':
                view_all_missions()
            elif choice == '5':
                view_mission_log()
            elif choice == '6':
                cancel_mission()
            elif choice == '7':
                print("Exiting Starlight Ventures Drone Command. Shutting down simulation...")
                mission_control.simulation_running = False
                simulation_thread.join(timeout=5) # Give the thread a moment to finish
                database.close_db_connection()
                print("Goodbye!")
                sys.exit(0) # Exit cleanly
            else:
                print("Invalid choice. Please enter a number between 1 and 7.")
    except KeyboardInterrupt:
        print("\nCtrl+C detected. Exiting Starlight Ventures Drone Command. Shutting down simulation...")
        mission_control.simulation_running = False
        simulation_thread.join(timeout=5)
        database.close_db_connection()
        print("Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()