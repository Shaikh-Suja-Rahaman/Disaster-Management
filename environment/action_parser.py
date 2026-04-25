import json
import re

class ActionParser:
    def __init__(self, valid_zones, valid_resources, action_types):
        self.valid_zones = valid_zones + ["depot"]
        self.valid_resources = valid_resources
        self.action_types = action_types

    def parse(self, action_text):
        """
        Attempts to parse LLM text into a valid action JSON dict.
        Returns: (parsed_dict, format_reward_bonus)
        bonus: +0.3 (Attempt 1), +0.1 (Attempt 2), 0.0 (Attempt 3), -0.5 (Failure)
        """
        action_dict, parse_level = self._attempt_parse(action_text)
        
        if parse_level == -1:
             return {"action": "wait", "_parse_failed": True}, -0.5

        # Validate structure based on action_type
        if not self._validate_action(action_dict):
            return {"action": "wait", "_invalid_fields": True}, -0.5
            
        reward = {1: 0.3, 2: 0.1, 3: 0.0}.get(parse_level, -0.5)
        return action_dict, reward

    def _attempt_parse(self, text):
        # Attempt 1: Direct JSON
        try:
            parsed = json.loads(text.strip())
            if isinstance(parsed, dict) and "action" in parsed:
                return parsed, 1
        except json.JSONDecodeError:
            pass
            
        # Attempt 2: Regex '{...}'
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
                if isinstance(parsed, dict) and "action" in parsed:
                    return parsed, 2
            except json.JSONDecodeError:
                pass
                
        # Attempt 3: Heuristics
        text_lower = text.lower()
        if "dispatch" in text_lower:
            parts = text_lower.split()
            # extremely naive heuristic. Normally more robust RegEx is written. 
            pass # Keep it simple, just fail out to -0.5 if not clear
            
        if "wait" in text_lower:
            return {"action": "wait"}, 3
            
        return None, -1

    def _validate_action(self, act):
        # Must have action key
        if "action" not in act:
            return False
        
        a_type = act["action"]
        if a_type not in self.action_types:
            return False
            
        if a_type == "dispatch":
             if "resource" not in act or "from" not in act or "to" not in act or "units" not in act:
                 return False
             if act["resource"] not in self.valid_resources:
                 return False
             if act["from"] not in self.valid_zones or act["to"] not in self.valid_zones:
                 return False
             try:
                 units = int(act["units"])
                 if units <= 0: return False
             except:
                 return False

        elif a_type == "redirect":
             if "resource" not in act or "from" not in act or "to" not in act:
                 return False
             if act["resource"] not in self.valid_resources:
                 return False
             if act["from"] not in self.valid_zones or act["to"] not in self.valid_zones:
                 return False

        elif a_type == "request_info":
             if "zone" not in act: return False
             if act["zone"] not in self.valid_zones: return False

        elif a_type == "set_priority":
             if "zone" not in act or "priority" not in act: return False

        elif a_type == "coordinate":
             if "team_a" not in act or "team_b" not in act or "zone" not in act: return False

        return True
