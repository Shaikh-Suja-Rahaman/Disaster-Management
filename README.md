<<<<<<< HEAD
# DisasterResponseEnv

**A reinforcement learning training environment where a Large Language Model (LLM) learns to coordinate disaster response resources across an earthquake-struck city.**

## Problem Statement
During a disaster, coordinators have minutes to decide where to send critical resources, often operating with incomplete information. Poor decisions cost lives. Current tools are static maps and radio calls. AI models have the potential to learn complex dispatch heuristics, but there is no available training environment to explore and reinforce their reasoning under conditions of extreme scarcity and uncertainty. This environment targets that capability gap.

## Environment Overview
The simulation divides a city into 6 distinct zones (North, South, East, West, Central, Industrial), each with varied population density and infrastructure. The agent manages:
- **3 Hospitals** (each with isolated capacities)
- **3 Resource Types** (Ambulances, Rescue Teams, Supply Trucks)
- 25 Discrete Timesteps

Resources originate from a central depot and take turns to transit. Casualties actively deteriorate over time.

## Observation Space
The agent receives entirely partial, noisy observations shaped by the current "comms" condition in an individual zone:
- **Timestep** (0 - 25)
- **Available/Deployed Resources** mapping out supply availability.
- **Hospital Status** (current capacities vs total beds)
- **Zone Reports**:
  - `Clear`: Exact critical and stable patient counts.
  - `Degraded`: Approximate patient counts (+/- 30% stochastic noise).
  - `Dark`: "Unknown" data. Must actively request info to penetrate.
- **New Events** (Aftershocks, road collapses)

## Action Space
The agent can output exactly *one* valid JSON structure per tick:
1. `{"action": "dispatch", "resource": "ambulance", "from": "depot", "to": "zone_central", "units": 2}`
2. `{"action": "redirect", "resource": "ambulance", "from": "zone_north", "to": "zone_east"}`
3. `{"action": "request_info", "zone": "zone_south"}`
4. `{"action": "set_priority", "zone": "zone_central", "priority": "balanced"}`
5. `{"action": "coordinate", "team_a": "alpha", "team_b": "bravo", "zone": "zone_industrial"}`
6. `{"action": "wait"}`

## Reward Functions
The environment features 5 independent reward functions spanning a combined [-15, +20] distribution:
- **R1: Lives Saved (40%)**: `(total_spawned - deaths) / total_spawned * 4.0`
- **R2: Resource Efficiency (20%)**: `(1 - wasted_dispatches / total_dispatches) * 2.0`
- **R3: Zone Coverage (20%)**: Emphasizes multi-zone distributions.
- **R4: Hospital Overflow (20%)**: Heavily penalizes sending patients to a full hospital block.
- **R5: Format Compliance (Step)**: Strict negative rewards per tick for malformed LLM outputs.

*Anti-gaming penalities include massive negative feedback loops for heavy resource concentration grouping and passive negligence drops.*

## Training Setup
- **Warm-start (SFT)**: 5,000 episode instances generated over a naive "greedy oracle" to lock-in standard output formatting syntax (Phase 1).
- **GRPO**: Conducts a multi-difficulty curriculum using HuggingFace TRL (Phase 2).
- **Core Engine**: Unsloth fine-tuned QwEn2-7B.

## Results
Untrained agents completely neglect dark zones and focus single dimensionally on the `zone_central`, resulting in sweeping death counts traversing > 70 casualties.
Trained variants actively verify blind zones by deploying `request_info` triggers and balance patient loads efficiently over hospital endpoints, securing casualties averaging around 8.

*(Plots placeholder - Check `assets/reward_curve.png`)*

## How to Run
This environment operates purely natively over a FastAPI OpenEnv bridge deployment.

Locally:
```bash
pip install -r requirements.txt
uvicorn server.app:app --reload
```

## Relevant Links
- **YouTube Demo / Pitch**: [Coming soon]
- **Colab Notebook Base**: [Coming soon - check `training/disaster_rl_training.ipynb`]

## Team
- **Shaikh Suja Rahaman**
- **Pushkar**
- **Abdul**
=======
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

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
>>>>>>> 6f1093790ad3549a4a1537e04cf44284133c4923
