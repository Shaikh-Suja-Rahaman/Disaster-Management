from fastapi.testclient import TestClient
from server.app import app
import json

client = TestClient(app)

def run_tests():
    print("Testing /health")
    response = client.get("/health")
    assert response.status_code == 200
    print("Health OK\n", response.json())

    print("Testing /reset")
    reset_payload = {"difficulty": "easy"}
    response = client.post("/reset", json=reset_payload)
    if response.status_code != 200:
        print("Reset Error:\n", response.json())
        return
    reset_data = response.json()
    print("Reset OK, session ID:\n", reset_data["session_id"])
    print("Initial observation:\n", reset_data["observation"])
    session_id = reset_data["session_id"]
    
    print("Testing /step")
    step_payload = {
        "session_id": session_id,
        "action_text": '{"action": "wait"}'
    }
    response = client.post("/step", json=step_payload)
    if response.status_code != 200:
        print("Step Error:", response.json())
        return
    step_data = response.json()
    print("Step OK, reward:\n", step_data["reward"], "\ndone:\n", step_data["done"])
    
    print("Testing /state")
    response = client.get(f"/state/{session_id}")
    if response.status_code != 200:
        print("State Error:\n", response.json())
        return
    state_data = response.json()
    print("State OK, step count:\n", state_data["state"]["step"])
    
    print("All tests passed.")

if __name__ == "__main__":
    run_tests()
