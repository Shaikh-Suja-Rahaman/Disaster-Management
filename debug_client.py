import requests
url = "https://sujarahaman-disaster-env-openenv.hf.space"
resp_reset = requests.post(f"{url}/reset", json={"difficulty": "easy"})
data_reset = resp_reset.json()
print("RESET:", data_reset)

session_id = data_reset.get("session_id")
action_json_str = '{"action": "dispatch", "resource": "ambulance", "from": "depot", "to": "zone_central", "units": 2}'
resp_step = requests.post(f"{url}/step", json={
    "session_id": session_id,
    "action_text": action_json_str
})
print("STEP STATUS CODE:", resp_step.status_code)
print("STEP RAW:", resp_step.text)
