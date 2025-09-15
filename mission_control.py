# mission_control.py
import time
import random
import database
import models

# Global Variables:
simulation_running = False  # A boolean flag to control the simulation loop.

def advance_time_for_fleet():
    """
    The core logic engine. It gets all active drones, reduces their remaining
    mission time by one minute, simulates random events, and triggers mission completion.
    """
    active_drones_records = database.get_drones_by_mission_status('ACTIVE')
    if not active_drones_records:
        # print("No active missions to advance.") # Can be noisy
        return

    # print("\n--- Advancing simulation by 1 minute ---")
    for record in active_drones_records:
        drone = models.get_drone_object(record)
        if not drone:
            continue

        drone.mission_turns_remaining -= 1
        database.log_mission_entry(drone.drone_id, f"Mission '{drone.mission_name}' for {drone.call_sign}: {drone.mission_turns_remaining} minutes remaining.")
        # print(f"Drone {drone.call_sign} mission '{drone.mission_name}': {drone.mission_turns_remaining} minutes remaining.")

        # Simulate random events (e.g., damage)
        if random.random() < 0.05: # 5% chance of a random event per minute
            event_type = random.choice(["damage", "minor malfunction"])
            if event_type == "damage":
                drone.take_damage()
            elif event_type == "minor malfunction":
                database.log_mission_entry(drone.drone_id, f"Drone {drone.call_sign} experienced a minor malfunction on mission '{drone.mission_name}'.")
                print(f"Alert: Drone {drone.call_sign} experienced a minor malfunction on mission '{drone.mission_name}'.")

        if drone.mission_turns_remaining <= 0:
            planet_record = database.get_planet_by_id(drone.current_planet_id)
            if planet_record:
                drone.perform_mission(planet_record) # Trigger mission completion logic
            else:
                database.log_mission_entry(drone.drone_id, f"Mission '{drone.mission_name}' completed for {drone.call_sign} but planet data missing.")
                print(f"Warning: Mission '{drone.mission_name}' completed for {drone.call_sign} but planet data missing.")
                drone.mission_status = 'COMPLETED'
                drone.status = 'IDLE'
                drone.current_planet_id = None
                drone.mission_name = None
            # Ensure the drone's final state is saved after perform_mission
            database.update_drone(drone)
        else:
            # If mission is not complete, just update the remaining turns
            database.update_drone(drone)

def simulation_loop():
    """
    The main loop for the real-time simulation. It calls advance_time_for_fleet() every 60 seconds.
    """
    global simulation_running
    print("Simulation started in background...")
    while simulation_running:
        advance_time_for_fleet()
        time.sleep(60) # Simulate 1 minute per actual minute
    print("Simulation stopped.")

def start_simulation():
    """Sets the simulation_running flag to True."""
    global simulation_running
    simulation_running = True

def stop_simulation():
    """Sets the simulation_running flag to False."""
    global simulation_running
    simulation_running = False