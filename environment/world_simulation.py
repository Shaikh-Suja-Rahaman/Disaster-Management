import random
import copy
from .constants import ZONES, HOSPITALS, TOTAL_STEPS, DIFFICULTY_LEVELS, DEPOT_DISTANCES

class WorldSimulation:
    def __init__(self):
        self.state = {}
        
    def initialize(self, difficulty="easy", seed=None):
        if seed is not None:
            random.seed(seed)
        else:
            random.seed()
        
        self.difficulty_name = difficulty
        self.difficulty = DIFFICULTY_LEVELS.get(difficulty, DIFFICULTY_LEVELS["easy"])
        self.step = 0
        self.is_done = False
        
        self.total_deaths = 0
        self.total_critical_patients_ever_spawned = 0
        
        self.zones = {}
        for z_name in self.difficulty["active_zones"]:
            structural_damage = random.randint(0, 10)
            initial_critical = max(0, int(random.gauss(structural_damage * 2, 2)))
            initial_stable = max(0, int(random.gauss(structural_damage * 3, 3)))
            
            self.total_critical_patients_ever_spawned += initial_critical
            
            self.zones[z_name] = {
                "structural_damage": structural_damage,
                "critical": initial_critical,
                "stable": initial_stable,
                "comms_status": "clear",
                "road_accessibility": 1.0,
                "active_resources": {"ambulance": 0, "rescue_team": 0, "supply_truck": 0},
                "distances": copy.deepcopy(ZONES[z_name]["distances"])
            }
            
        self.resources = {
            "ambulance": {"depot": self.difficulty["resources"]["ambulance"]},
            "rescue_team": {"depot": self.difficulty["resources"]["rescue_team"]},
            "supply_truck": {"depot": self.difficulty["resources"]["supply_truck"]}
        }
        for z in self.difficulty["active_zones"]:
            for r in ["ambulance", "rescue_team", "supply_truck"]:
                self.resources[r][z] = 0
                
        self.in_transit_resources = []
        
        self.hospitals = copy.deepcopy(HOSPITALS)
        for h in self.hospitals.values():
            h["current_patients"] = 0
            h["is_full"] = False
            h["priority"] = "critical_first"
            h["overflow_events"] = 0
            
        self.new_events = []
        self.completed_dispatches = 0
        self.wasted_dispatches = 0 
        
        self.coordination_bonuses = {}
        
    def tick(self):
        if self.is_done:
            return
            
        self.new_events = []
        
        # 1. Patient deterioration
        for z_name, z_data in self.zones.items():
            if z_data["critical"] > 0:
                if z_data["active_resources"]["ambulance"] == 0:
                    deterioration_count = int(z_data["critical"] * ZONES[z_name]["deterioration_rate"])
                    if deterioration_count == 0 and z_data["critical"] >= 1:
                        if random.random() < ZONES[z_name]["deterioration_rate"]:
                            deterioration_count = 1
                    
                    deterioration_count = min(z_data["critical"], deterioration_count)
                    self.total_deaths += deterioration_count
                    z_data["critical"] -= deterioration_count

        rate_base = self.difficulty["incident_rate_base"]
            
        # 2. New incident generation
        for z_name, z_data in self.zones.items():
            base_lambda = rate_base * ZONES[z_name]["incident_rate_multiplier"] * (z_data["structural_damage"] + 1) / 5.0
            new_critical = self._poisson(base_lambda * 0.3)
            new_stable = self._poisson(base_lambda * 0.7)
            
            z_data["critical"] += new_critical
            z_data["stable"] += new_stable
            self.total_critical_patients_ever_spawned += new_critical
            
        # 3. Stable-to-critical progression
        for z_name, z_data in self.zones.items():
            progression_count = sum(1 for _ in range(z_data["stable"]) if random.random() < 0.15)
            z_data["stable"] -= progression_count
            z_data["critical"] += progression_count
            self.total_critical_patients_ever_spawned += progression_count

        # 4. Resource transit
        surviving_transit = []
        for transit in self.in_transit_resources:
            transit["turns_remaining"] -= 1
            if transit["turns_remaining"] <= 0:
                dest = transit["to"]
                r_type = transit["type"]
                if dest in self.zones:
                    self.resources[r_type][dest] += 1
                    self.zones[dest]["active_resources"][r_type] += 1
                elif dest == "depot":
                    self.resources[r_type]["depot"] += 1
            else:
                surviving_transit.append(transit)
        self.in_transit_resources = surviving_transit

        # 5. Hospital processing
        for z_name, z_data in self.zones.items():
            amb_count = z_data["active_resources"]["ambulance"]
            if amb_count > 0:
                transport_capacity = amb_count * 2
                
                taken_crit = min(z_data["critical"], transport_capacity)
                z_data["critical"] -= taken_crit
                transport_capacity -= taken_crit
                
                taken_stable = min(z_data["stable"], transport_capacity)
                z_data["stable"] -= taken_stable
                
                total_taken = taken_crit + taken_stable
                if total_taken > 0:
                    h_dists = {h: z_data["distances"].get(h, 99) for h in self.hospitals.keys()}
                    sorted_h = sorted(h_dists.items(), key=lambda x: x[1])
                    for h_name, dist in sorted_h:
                        if total_taken == 0:
                            break
                        h_data = self.hospitals[h_name]
                        space_left = h_data["capacity"] - h_data["current_patients"]
                        if space_left > 0:
                            admitted = min(total_taken, space_left)
                            h_data["current_patients"] += admitted
                            total_taken -= admitted
                            if h_data["current_patients"] >= h_data["capacity"]:
                                h_data["is_full"] = True
                                h_data["overflow_events"] += 1
                    
                    if total_taken > 0:
                        # Reroute simulation effectively consumes the ambulance for an extra turn or causes overflow event penalty
                        pass 

        for h_name, h_data in self.hospitals.items():
            processed = min(h_data["current_patients"], h_data["processing_rate"])
            h_data["current_patients"] -= processed
            if h_data["current_patients"] < h_data["capacity"]:
                h_data["is_full"] = False

        # 6. Comms events (medium/hard)
        comms_degrade_chance = self.difficulty["comms_degradation_chance"]
        if comms_degrade_chance > 0.0:
            for z_name, z_data in self.zones.items():
                r = random.random()
                if z_data["comms_status"] == "clear" and r < comms_degrade_chance:
                    z_data["comms_status"] = "degraded"
                elif z_data["comms_status"] == "degraded" and r < (comms_degrade_chance / 2.0):
                    z_data["comms_status"] = "dark"
                
                if z_data["comms_status"] == "degraded" and random.random() < 0.05:
                    z_data["comms_status"] = "clear"
                elif z_data["comms_status"] == "dark" and random.random() < 0.01:
                    z_data["comms_status"] = "degraded"

        # 7. Road events (hard)
        road_collapse_chance = self.difficulty["road_collapse_chance"]
        if road_collapse_chance > 0.0:
            for z_name, z_data in self.zones.items():
                if random.random() < road_collapse_chance:
                    z_data["road_accessibility"] = max(0.2, z_data["road_accessibility"] - 0.2)
                    self.new_events.append(f"Road damage reported in {z_name}")
                    
        # 8. Aftershocks (hard)
        aftershock_chance = self.difficulty["aftershock_chance"]
        if aftershock_chance > 0:
            if random.random() < aftershock_chance:
                target_zone = random.choice(list(self.zones.keys()))
                spike = random.randint(10, 20)
                self.zones[target_zone]["critical"] += spike
                self.total_critical_patients_ever_spawned += spike
                self.new_events.append(f"Aftershock reported in {target_zone}")

        for z in list(self.coordination_bonuses.keys()):
            self.coordination_bonuses[z] -= 1
            if self.coordination_bonuses[z] <= 0:
                del self.coordination_bonuses[z]
                
        # 9. Step counter increment
        self.step += 1
        
        # 10. Episode termination check
        if self.step >= TOTAL_STEPS:
            self.is_done = True
            for z_data in self.zones.values():
                self.total_deaths += z_data["critical"]
                z_data["critical"] = 0

    def _poisson(self, lam):
        L = 2.71828 ** -lam
        k = 0
        p = 1
        while p > L:
            k += 1
            p *= random.random()
        return max(0, k - 1)
        
    def get_full_state(self):
        return {
            "step": self.step,
            "is_done": self.is_done,
            "total_deaths": self.total_deaths,
            "total_critical_patients_ever_spawned": self.total_critical_patients_ever_spawned,
            "zones": copy.deepcopy(self.zones),
            "resources": copy.deepcopy(self.resources),
            "in_transit_resources": copy.deepcopy(self.in_transit_resources),
            "hospitals": copy.deepcopy(self.hospitals),
            "new_events": list(self.new_events),
            "coordination_bonuses": copy.deepcopy(self.coordination_bonuses),
            "completed_dispatches": self.completed_dispatches,
            "wasted_dispatches": self.wasted_dispatches
        }
        
    def dispatch_resource(self, r_type, from_loc, to_loc):
        if self.resources[r_type].get(from_loc, 0) > 0:
            self.resources[r_type][from_loc] -= 1
            if from_loc != "depot":
                self.zones[from_loc]["active_resources"][r_type] -= 1
            
            if from_loc == "depot":
                dist = DEPOT_DISTANCES.get(to_loc, 3)
            else:
                dist = self.zones[from_loc]["distances"].get(to_loc, 3)
                
            dist = max(1, int(dist / self.zones[to_loc]["road_accessibility"])) if to_loc in self.zones else dist
            
            self.in_transit_resources.append({"type": r_type, "from": from_loc, "to": to_loc, "turns_remaining": dist})
            
            self.completed_dispatches += 1
            if to_loc in self.zones and self.zones[to_loc]["critical"] == 0 and self.zones[to_loc]["stable"] == 0:
                self.wasted_dispatches += 1
                
            return True
        return False
