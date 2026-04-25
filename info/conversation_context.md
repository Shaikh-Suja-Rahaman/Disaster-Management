# Project Context: DisasterResponseEnv Hackathon

This document preserves the context, key decisions, and critical training steps developed throughout the configuration and deployment of the OpenEnv Disaster Management Hackathon project.

## 1. Project Architecture (Locally & HuggingFace)
We successfully built a 4-layer architecture meeting all OpenEnv constraints:
- **Simulation Engine (`world_simulation.py`)**: A highly robust, deterministic tracking engine balancing zone casualties, hospital capacities, and random disasters over 25 discrete timesteps.
- **OpenEnv Wrapper (`disaster_env.py` & `action_parser.py`)**: Wraps the engine. Features a triple-cascade parser to gently penalize the LLM for bad JSON instead of instantly crashing. 
- **Reward Functions (`reward_functions.py`)**: Computes bounds over 5 factors [R1-R5] maximizing for Lives Saved, Resource efficiency, and Zone Multi-Coverage.
- **Deployment (`server/app.py` & `Dockerfile`)**: We built a stateless FastAPI backend tracking distinct sessions inside memory buffers. When pushed to the HuggingFace Hub, this container seamlessly exposes `GET /` (Redirects to `/docs` Swagger UI), `POST /reset`, `POST /step`, and `GET /state`. 

📌 **Status:** Completely validated. The HuggingFace Space API successfully accepts interactions and yields logical rewards.

## 2. Training Roadmap
The hackathon tasks require pushing an LLM to play this environment to achieve positive rewards. We divided this into two phases:

### Phase 1: Supervised Fine-Tuning (SFT) - Teaching JSON Formatting
- **Data Generation**: Ran `training/sft_data_generator.py` locally to produce `sft_dataset.jsonl` (500-5000 prompt examples of perfect formatting strings mapping to an automated greedy oracle).
- **Colab Platform Setup**: 
  - Ran on Google Colab using **T4 GPU**, leveraging **Unsloth** framework with `4-bit` quantization.
  - Sued **Qwen2.5-3B-Instruct** (or 7B-Instruct) as the base reasoning engine. 
- **OOM Error Resolution**: Colab memory runs out fast during active training. Successfully bypassed CUDA `OutOfMemory` crashes by explicitly stepping `per_device_train_batch_size=1` and `gradient_accumulation_steps=8` using the `trl` wrapper wrapper.
- **Result Metrics**: Hit `~0.030 Loss` around Step 80, confirming ironclad rote memorization of JSON rules.
- **Persistency Protocols**: Passed functions for securing `.save_pretrained()` weights into local Google Drive mounts or publishing via `huggingface_hub` keys remotely.

### Phase 2: GRPO / Reinforcement Learning - The Core Hackathon Loop
- We verified connections linking the Colab GPU logic actively to the deployed API hub through a lightweight, clean `requests` client wrapper.
- **Next Primary Execution Steps for the Team:** Enveloping the inference test-hook loop into a fully recursive TRL GRPO sequence, passing the `step` rewards backward linearly via log probabilities, and pushing the `Qwen` base brain toward optimal dynamic gameplay logic across multi-turn sessions (avoiding overflowed hospitals + searching dark zones dynamically).

## Relevant Links
- **Space UI Endpoint**: https://huggingface.co/spaces/sujarahaman/disaster-env-openenv
- **OpenEnv Base Hub**: https://openenv.io
