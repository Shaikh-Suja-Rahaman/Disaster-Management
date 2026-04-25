import copy
import random

class ObservationBuilder:
    def __init__(self):
        pass

    def build_observation(self, state):
        obs = {
            "timestep": state["step"],
            "resources_available": {
                "ambulances": {},
                "rescue_teams": {},
                "supply_trucks": {}
            },
            "hospital_status": {},
            "zone_reports": {},
            "new_events": state["new_events"],
            "total_deaths_so_far": state["total_deaths"],
            "warning": "" # Added for warnings like remaining steps
        }

        # Map internal resource names back to standard representation
        resource_map = {"ambulance": "ambulances", "rescue_team": "rescue_teams", "supply_truck": "supply_trucks"}
        for internal_rt, res_dict in state["resources"].items():
            mapped_rt = resource_map[internal_rt]
            for loc, count in res_dict.items():
                if loc == "depot":
                    obs["resources_available"][mapped_rt]["depot"] = count
                else:
                    if count > 0:
                        obs["resources_available"][mapped_rt][loc] = count

            obs["resources_available"][mapped_rt]["in_transit"] = sum(
                1 for t in state["in_transit_resources"] if t["type"] == internal_rt
            )

        # Hospitals
        for h_name, h_data in state["hospitals"].items():
            obs["hospital_status"][h_name] = {
                "location": h_data["zone"],
                "capacity": h_data["capacity"],
                "current_patients": h_data["current_patients"],
                "is_full": h_data["is_full"]
            }

        # Zone reports with obfuscation logic
        for z_name, z_data in state["zones"].items():
            status = z_data["comms_status"]
            report = {
                "comms": status
            }

            if status == "clear":
                report["critical"] = z_data["critical"]
                report["stable"] = z_data["stable"]
            elif status == "degraded":
                c_noise = random.randint(-int(z_data["critical"]*0.3), int(z_data["critical"]*0.3)) if z_data["critical"] else 0
                s_noise = random.randint(-int(z_data["stable"]*0.3), int(z_data["stable"]*0.3)) if z_data["stable"] else 0
                report["critical"] = max(0, z_data["critical"] + c_noise)
                report["stable"] = max(0, z_data["stable"] + s_noise)
            elif status == "dark":
                report["critical"] = "unknown"
                report["stable"] = "unknown"
            
            obs["zone_reports"][z_name] = report
            
        remaining = 25 - state["step"]
        if remaining == 5:
            obs["warning"] = "Warning: 5 timesteps remaining."
        elif remaining == 2:
            obs["warning"] = "Warning: 2 timesteps remaining. All untreated critical patients will count as deaths at step 25."

        return obs
