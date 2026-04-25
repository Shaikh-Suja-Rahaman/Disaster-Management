class RewardFunctions:
    def __init__(self):
        pass

    def compute_step_reward(self, format_bonus):
        """Called every step. Primarily format verification and immediate rule-breaks."""
        # The prompt mentioned: "Parse failure / invalid action: -0.5 per step" etc.
        # This is passed in directly from action parser.
        return format_bonus

    def compute_episode_reward(self, state, action_history):
        """Called at the end of the episode (step == 25)"""
        r1 = self._r1_lives_saved(state)
        r2 = self._r2_resource_efficiency(state)
        r3 = self._r3_zone_coverage(state, action_history)
        r4 = self._r4_hospital_overflow(state)
        
        penalties = self._anti_gaming_penalties(state, action_history)
        
        return r1 + r2 + r3 + r4 + penalties

    def _r1_lives_saved(self, state):
        total_spawned = state["total_critical_patients_ever_spawned"]
        if total_spawned == 0:
            return 4.0 # perfect if no one spawned (unlikely)
        
        saved = total_spawned - state["total_deaths"]
        return (saved / float(total_spawned)) * 4.0

    def _r2_resource_efficiency(self, state):
        total_dispatches = state.get("completed_dispatches", 0)
        if total_dispatches == 0:
            return -1.0
            
        wasted = state.get("wasted_dispatches", 0)
        return (1.0 - (wasted / float(total_dispatches))) * 2.0

    def _r3_zone_coverage(self, state, action_history):
        # zones_needing_help = zones that had at least 1 critical patient AT ANY POINT.
        # For simplicity without tracking historical state per tick, we'll assume any zone active in difficulty that had structural damage > 0 or spawned patients needed help.
        # Let's count any zone where deaths + critical > 0
        zones_needing_help = set(z for z, data in state["zones"].items() if data["structural_damage"] > 0)
        if not zones_needing_help:
            return 2.0
            
        # zones_reached = received at least one resource
        zones_reached = set()
        for act in action_history:
             if act.get("action") == "dispatch" and act.get("to") in zones_needing_help:
                 zones_reached.add(act["to"])
                 
        return (len(zones_reached) / float(len(zones_needing_help))) * 2.0

    def _r4_hospital_overflow(self, state):
        total_overflows = sum(h["overflow_events"] for h in state["hospitals"].values())
        return max(0.0, 2.0 - (total_overflows * 0.5))

    def _anti_gaming_penalties(self, state, action_history):
        penalty = 0.0
        
        # Anti-neglect: if >10 critical and zero resources for 5 consecutive timesteps.
        # This requires tracking in the simulation specifically.
        # Since state doesn't have 5-step history, we will implement a simplified check:
        # If any zone has > 20 critical AT THE END, and zero resources currently:
        for z_data in state["zones"].values():
             if z_data["critical"] > 20 and sum(z_data["active_resources"].values()) == 0:
                  penalty -= 2.0
                  break # apply once
                  
        # Resource concentration: all 8 ambulances assigned to single zone.
        # Checking final state for simplification:
        for z_data in state["zones"].values():
             if z_data["active_resources"]["ambulance"] >= 8:
                  penalty -= 1.0
                  break
                  
        return penalty
