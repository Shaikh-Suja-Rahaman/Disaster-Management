import pytest
from environment.world_simulation import WorldSimulation
from environment.constants import TOTAL_STEPS

def test_world_simulation_initialization():
    sim = WorldSimulation()
    sim.initialize(difficulty="easy", seed=42)
    state = sim.get_full_state()
    assert state["step"] == 0
    assert len(state["zones"]) == 2 # Easy has 2 zones
    
    sim.initialize(difficulty="hard", seed=42)
    state = sim.get_full_state()
    assert len(state["zones"]) == 6 # Hard has 6
    
def test_simulation_ticks():
    sim = WorldSimulation()
    sim.initialize(difficulty="easy", seed=42)
    assert not sim.is_done
    
    # Tick loop to completion
    for _ in range(TOTAL_STEPS):
        sim.tick()
        
    assert sim.is_done
    state = sim.get_full_state()
    assert state["step"] == TOTAL_STEPS

def test_patient_deterioration_and_deaths():
    sim = WorldSimulation()
    sim.initialize(difficulty="easy", seed=42)
    # Give high initial critical to guarantee deterioration
    sim.zones["zone_central"]["critical"] = 100
    sim.zones["zone_central"]["active_resources"]["ambulance"] = 0
    
    sim.tick() 
    
    # Deterioration happened
    assert sim.total_deaths > 0
    assert sim.zones["zone_central"]["critical"] < 100

def test_resource_dispatch_and_transit():
    sim = WorldSimulation()
    sim.initialize(difficulty="easy", seed=42)
    
    # 4 ambulances at depot
    assert sim.resources["ambulance"]["depot"] == 4
    
    # Dispatch 1 ambulance directly to a zone
    success = sim.dispatch_resource("ambulance", "depot", "zone_central")
    assert success
    assert sim.resources["ambulance"]["depot"] == 3
    assert len(sim.in_transit_resources) == 1
    
    # advance ticks, should arrive
    turns_needed = sim.in_transit_resources[0]["turns_remaining"]
    for _ in range(turns_needed):
        sim.tick()
        
    # Check if resource arrived
    assert len(sim.in_transit_resources) == 0
    assert sim.resources["ambulance"]["zone_central"] == 1
    assert sim.zones["zone_central"]["active_resources"]["ambulance"] == 1
