import json

SYSTEM_PROMPT = """You are an AI coordinator managing resources in an earthquake-struck city.
Your goal is to save lives by dispatching resources effectively across 6 zones over 25 timesteps.
You receive observations about zone structural damage, patient counts, and available resources.

Valid Zones: zone_north, zone_south, zone_east, zone_west, zone_central, zone_industrial, depot
Valid Resources: ambulance, rescue_team, supply_truck

You must output EXACTLY ONE JSON action per step. Valid actions:
1. {"action": "dispatch", "resource": "ambulance", "from": "depot", "to": "zone_central", "units": 2}
2. {"action": "redirect", "resource": "ambulance", "from": "zone_north", "to": "zone_east"}
3. {"action": "request_info", "zone": "zone_south"}
4. {"action": "set_priority", "zone": "zone_central", "priority": "balanced"}
5. {"action": "coordinate", "team_a": "alpha", "team_b": "bravo", "zone": "zone_industrial"}
6. {"action": "wait"}

Rules:
- Hospitals fill up quickly. Transport capacity is limited. Do not send resources if they aren't needed.
- If Comms are 'dark', counts are unknown. You should use request_info to probe if needed.
- Your output must be parseable JSON. Do not include introductory text.
"""

def format_observation_prompt(obs_dict):
    return f"""Current Observation:
{json.dumps(obs_dict, indent=2)}

Please provide your next action in JSON format.
"""
