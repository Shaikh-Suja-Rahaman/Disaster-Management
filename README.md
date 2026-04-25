---
title: Disaster Env Openenv
emoji: 😻
colorFrom: indigo
colorTo: yellow
sdk: docker
pinned: false
license: mit
short_description: OpenEnv disaster response environment for RL training
---

# 🚨 OpenEnv: DisasterResponseEnv

An advanced, multi-turn Reinforcement Learning environment designed to test LLM strategic resource allocation under partial observability and critical time constraints.

* **Live Hugging Face Space**: [sujarahaman/disaster-env-openenv](https://huggingface.co/spaces/sujarahaman/disaster-env-openenv)
* **Live LLM Agent (Qwen 3B)**: [sujarahaman/disaster-response-qwen-3b](https://huggingface.co/sujarahaman/disaster-response-qwen-3b)
* **Training Pipeline**: [Disaster_RL_Final_Submission.ipynb](./training/Disaster_RL_Final_Submission.ipynb)
* **Video Presentation**: [INSERT YOUTUBE/LOOM LINK HERE]

---

## 📖 1. The Problem (Why This Matters)
Most LLM benchmarks rely on static Q&A datasets (MMLU) or perfect-information games (Chess). Real-world logistics—especially disaster management—are entirely different. When an earthquake strikes, communication towers fail (partial observability), hospitals overflow (capacity constraints), and patients deteriorate dynamically (time-series decay). 

We built **DisasterResponseEnv** to teach an LLM something it currently cannot do well: **Coordinating scarce resources over multiple turns while dealing with delayed feedback and hidden information.**

## 🌍 2. The Environment (What the Agent Sees & Does)
The environment consists of 6 simulated city zones, 3 hospitals, and a vehicle depot.
* **Observation State**: The agent receives JSON telemetry on patient counts (`stable`, `critical`), communication status (`clear`, `dark`), and ambulance availability. 
* **Partial Observability**: If a zone goes "dark", counts are hidden. The agent must spend a turn to dispatch a `rescue_team` to scout before sending ambulances.
* **Action Space**: The agent must output perfectly formatted, rigid JSON arrays (e.g. `{"action": "dispatch", "resource": "ambulance", "to": "zone_central", "units": 2}`).

## 🎯 3. The Reward Signal (Hard to Game)
Our reward function uses OpenEnv's composable scoring to avoid simple exploiting:
1. **Survival Bonus**: High positive rewards for successfully transporting critical patients to hospitals within the 25-timestep window.
2. **Fatality Penalty**: Massive negative rewards for patient deaths due to inaction.
3. **Efficiency Penalty**: Minor negative rewards for dispatching ambulances to empty zones or attempting to bypass capacity constraints at full hospitals.
4. **Format Adherence**: Immediate termination for failing to generate parsable JSON.

## 📈 4. Training Results & Evidence
We successfully connected our HuggingFace Space Environment directly to Google Colab, allowing a raw **Qwen-2.5-3B** model to play against the simulation. 
1. **Phase 1 (SFT)**: We used Unsloth to teach the model strict JSON formatting using a baseline 500-step trajectory dataset (uploaded in this repo).
2. **Phase 2 (Expert Iteration RL)**: We ran active reinforcement learning. The agent generated outputs against the live environment state; if the episode achieved a positive reward, we immediately fine-tuned those exact JSON actions into the LoRA adapters to enforce winning strategies.

### Reward Curve
![RL Training Progress](./training_reward_curve.png)
*> Caption: The training loop demonstrates the model successfully navigating initial negative penalties (invalid mapping) and rapidly climbing to steady positive reward values as it learns to coordinate ambulances over 25 episodes.*

---
### Local Installation
```bash
git clone https://huggingface.co/spaces/sujarahaman/disaster-env-openenv
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python3 -m uvicorn server.app:app --host 0.0.0.0 --port 7860
```
