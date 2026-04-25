import json
import random
from environment.disaster_env import DisasterResponseEnv
from training.prompts import SYSTEM_PROMPT, format_observation_prompt

def generate_greedy_action(obs, env):
    # Oracle has perfect information roughly via simulation state
    state = env.state()
    
    # Check what we have at depot
    amb_at_depot = state["resources"]["ambulance"]["depot"]
    
    if amb_at_depot > 0:
        # find highest critical zone
        zones = [(z, data["critical"]) for z, data in state["zones"].items() if data["critical"] > 0]
        zones.sort(key=lambda x: x[1], reverse=True)
        
        if zones:
            target_zone = zones[0][0]
            # determine how many to send
            dispatch_count = min(amb_at_depot, max(1, zones[0][1] // 2))
            
            return {
                "action": "dispatch",
                "resource": "ambulance",
                "from": "depot",
                "to": target_zone,
                "units": dispatch_count
            }
            
    # if we have no ambulances at depot, check if we have any idle at zones and redirect
    for z, data in state["zones"].items():
        if data["active_resources"]["ambulance"] > 0 and data["critical"] == 0:
            # redirect to highest need
            zones = [(z_name, z_data["critical"]) for z_name, z_data in state["zones"].items() if z_data["critical"] > 0]
            zones.sort(key=lambda x: x[1], reverse=True)
            if zones:
                target_zone = zones[0][0]
                return {
                    "action": "redirect",
                    "resource": "ambulance",
                    "from": z,
                    "to": target_zone
                }
                
    return {"action": "wait"}

def run_sft_generation(episodes=200):
    dataset = []
    difficulties = ["easy", "medium", "hard"]
    
    for i in range(episodes):
        env = DisasterResponseEnv()
        # distribution approx 50e, 30m, 20h
        diff = "easy"
        if i > 100: diff = "medium"
        if i > 160: diff = "hard"
        
        obs = env.reset(difficulty=diff)
        done = False
        
        while not done:
            action = generate_greedy_action(obs, env)
            
            instruction = SYSTEM_PROMPT + "\n" + format_observation_prompt(obs)
            output = json.dumps(action)
            
            dataset.append({
                "instruction": instruction,
                "output": output
            })
            
            obs, reward, done = env.step(json.dumps(action))

    with open("sft_dataset.jsonl", "w") as f:
        for entry in dataset:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Generated {len(dataset)} SFT examples.")

if __name__ == "__main__":
    run_sft_generation(20) # test run
