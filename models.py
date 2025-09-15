# models.py
from abc import ABC, abstractmethod
import database


class Drone(ABC):
    """
    Abstract base class for all drone types.
    """

    def __init__(self, drone_id, call_sign, drone_type, status="AVAILABLE",
                 current_planet_id=None, cargo=None,
                 mission_total_turns=0, mission_turns_remaining=0,
                 mission_name=None, mission_status=None):
        self.drone_id = drone_id
        self.call_sign = call_sign
        self.drone_type = drone_type
        self.status = status
        self.current_planet_id = current_planet_id
        self.cargo = cargo
        self.mission_total_turns = mission_total_turns
        self.mission_turns_remaining = mission_turns_remaining
        self.mission_name = mission_name
        self.mission_status = mission_status

    @abstractmethod
    def perform_mission(self, planet_object: dict):
        """
        Defines the action a drone takes when its mission completes.
        Each child drone must implement this.
        """
        pass

    def take_damage(self):
        """Set status to MAINTENANCE and log event."""
        self.status = "MAINTENANCE"
        database.add_mission_log(self.drone_id, f"{self.call_sign} took damage and requires maintenance.")

    def abort_mission(self):
        """Abort current mission and mark as CANCELLED."""
        if self.mission_name:
            database.set_mission_status(self.mission_name, "CANCELLED", reason="Aborted by drone logic.")
        self.mission_status = "CANCELLED"

    def _log_activity(self, entry: str):
        """Helper to log mission activity."""
        if self.mission_name:
            database.add_mission_log(self.mission_name, entry)

    def _update_database_record(self):
        """Helper to persist changes back to database."""
        database.set_drone_status(self.drone_id, self.status)


class MiningDrone(Drone):
    def perform_mission(self, planet_object: dict):
        resource = planet_object.get("description", "resources")
        self.cargo = f"Extracted minerals from {planet_object['name']}"
        self._log_activity(f"{self.call_sign} mined {resource} on {planet_object['name']}")


class ScienceDrone(Drone):
    def perform_mission(self, planet_object: dict):
        self.cargo = f"Scientific data from {planet_object['name']}"
        self._log_activity(f"{self.call_sign} conducted experiments on {planet_object['name']}")


class ScoutDrone(Drone):
    def perform_mission(self, planet_object: dict):
        self.cargo = f"Survey data of {planet_object['name']}"
        self._log_activity(f"{self.call_sign} scouted {planet_object['name']}")


def get_drone_object(drone_record: dict) -> Drone:
    """
    Factory function: creates a Drone object from a DB record.
    """
    dtype = (drone_record.get("drone_type") or "").lower()
    if dtype == "mining":
        return MiningDrone(**drone_record)
    elif dtype == "science":
        return ScienceDrone(**drone_record)
    elif dtype == "scout":
        return ScoutDrone(**drone_record)
    else:
        raise ValueError(f"Unknown drone type: {drone_record.get('drone_type')}")
