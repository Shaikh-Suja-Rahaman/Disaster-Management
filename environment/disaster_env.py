try:
    from openenv import Environment
except ImportError:
    try:
        from openenv.core.env_server.interfaces import Environment
    except ImportError:
        class Environment:
            pass

from .world_simulation import WorldSimulation
from .observation_builder import ObservationBuilder
from .action_parser import ActionParser
from .reward_functions import RewardFunctions
from .constants import VALID_ZONES, RESOURCES, ACTION_TYPES

class DisasterResponseEnv(Environment):
    def __init__(self):
        super().__init__()
        self.world = WorldSimulation()
        self.obs_builder = ObservationBuilder()
        self.action_parser = ActionParser(VALID_ZONES, RESOURCES, ACTION_TYPES)
        self.reward_funcs = RewardFunctions()
        
        self.action_history = []
        self.info_requests = {} # zone -> timestamp of last request_info
        self._current_obs = None
        
    def reset(self, difficulty="easy", seed=None):
        self.world.initialize(difficulty=difficulty, seed=seed)
        self.action_history = []
        self.info_requests = {}
        
        full_state = self.world.get_full_state()
        self._current_obs = self.obs_builder.build_observation(full_state)
        return self._current_obs

    def step(self, action_text):
        if self.world.is_done:
            return self._current_obs, 0.0, True

        parsed_action, step_reward = self.action_parser.parse(action_text)
        
        # Enforce request_info cooldown
        if parsed_action.get("action") == "request_info":
            z = parsed_action.get("zone")
            last_req = self.info_requests.get(z, -100)
            if self.world.step - last_req < 3:
                parsed_action = {"action": "wait", "_reason": "cooldown"}
                step_reward -= 0.5
            else:
                self.info_requests[z] = self.world.step
                if z in self.world.zones and self.world.zones[z]["comms_status"] != "clear":
                    # request_info successfully overrides observation for this step
                    pass # Handled in a more complex setup; for now action is just logged.

        self.action_history.append(parsed_action)
        
        # Apply action logic to world directly
        a_type = parsed_action.get("action")
        if a_type == "dispatch":
            self.world.dispatch_resource(
                parsed_action.get("resource"), 
                parsed_action.get("from"), 
                parsed_action.get("to")
            ) # Simplified logic. If invalid, does nothing but format is valid.
        elif a_type == "coordinate":
            # Just add efficiency bonus
            z = parsed_action.get("zone")
            self.world.coordination_bonuses[z] = 3
            
        # Tick world
        self.world.tick()
        
        # Compute rewards
        full_state = self.world.get_full_state()
        self._current_obs = self.obs_builder.build_observation(full_state)
        
        done = self.world.is_done
        total_reward = step_reward
        if done:
            total_reward += self.reward_funcs.compute_episode_reward(full_state, self.action_history)
            
        return self._current_obs, total_reward, done

    def state(self):
        """Returns ground truth state"""
        if hasattr(self, 'world'):
            return self.world.get_full_state()
        return {}
