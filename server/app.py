from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uuid

from environment.disaster_env import DisasterResponseEnv

app = FastAPI(title="DisasterResponseEnv", version="1.0.0")

# In-memory dictionary for multiple active sessions
sessions: Dict[str, DisasterResponseEnv] = {}

class ResetRequest(BaseModel):
    difficulty: str = "easy"
    seed: Optional[int] = None

class StepRequest(BaseModel):
    session_id: str
    action_text: str

@app.get("/")
def root():
    # Redirect base HF Spaces URL to the FastAPI docs
    return RedirectResponse(url="/docs")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/reset")
def reset_env(req: ResetRequest):
    env = DisasterResponseEnv()
    obs = env.reset(difficulty=req.difficulty, seed=req.seed)
    
    session_id = str(uuid.uuid4())
    sessions[session_id] = env
    
    return {
        "session_id": session_id,
        "observation": obs
    }

@app.post("/step")
def step_env(req: StepRequest):
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
        
    env = sessions[req.session_id]
    obs, reward, done = env.step(req.action_text)
    
    # Optional memory cleanup if done
    if done:
        pass # we might keep it so state() can be queried later
        
    return {
        "observation": obs,
        "reward": reward,
        "done": done
    }

@app.get("/state/{session_id}")
def get_state(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
        
    env = sessions[session_id]
    return {"state": env.state()}

