# environment/constants.py

ZONES = {
    "zone_north": {
        "type": "residential",
        "population": "medium",
        "incident_rate_multiplier": 1.0,
        "deterioration_rate": 0.2, # % of critical patients dying if unattended
        "distances": {"hospital_a": 3, "hospital_b": 1, "hospital_c": 5, "depot": 3, "zone_south": 5, "zone_east": 4, "zone_west": 3, "zone_central": 3, "zone_industrial": 6}
    },
    "zone_south": {
        "type": "dense residential",
        "population": "high",
        "incident_rate_multiplier": 1.5,
        "deterioration_rate": 0.3,
        "distances": {"hospital_a": 2, "hospital_b": 5, "hospital_c": 4, "depot": 2, "zone_north": 5, "zone_east": 3, "zone_west": 4, "zone_central": 2, "zone_industrial": 4}
    },
    "zone_east": {
        "type": "industrial (heavy infrastructure)",
        "population": "low",
        "incident_rate_multiplier": 0.8,
        "deterioration_rate": 0.25,
        "distances": {"hospital_a": 3, "hospital_b": 4, "hospital_c": 1, "depot": 3, "zone_north": 4, "zone_south": 3, "zone_west": 6, "zone_central": 3, "zone_industrial": 2}
    },
    "zone_west": {
        "type": "suburban",
        "population": "medium",
        "incident_rate_multiplier": 0.9,
        "deterioration_rate": 0.15,
        "distances": {"hospital_a": 4, "hospital_b": 3, "hospital_c": 6, "depot": 4, "zone_north": 3, "zone_south": 4, "zone_east": 6, "zone_central": 4, "zone_industrial": 7}
    },
    "zone_central": {
        "type": "commercial + government",
        "population": "high",
        "incident_rate_multiplier": 1.8,
        "deterioration_rate": 0.25,
        "distances": {"hospital_a": 1, "hospital_b": 3, "hospital_c": 3, "depot": 1, "zone_north": 3, "zone_south": 2, "zone_east": 3, "zone_west": 4, "zone_industrial": 5}
    },
    "zone_industrial": {
        "type": "factories + warehouses",
        "population": "low",
        "incident_rate_multiplier": 1.2,
        "deterioration_rate": 0.35, # Hazards
        "distances": {"hospital_a": 5, "hospital_b": 6, "hospital_c": 2, "depot": 5, "zone_north": 6, "zone_south": 4, "zone_east": 2, "zone_west": 7, "zone_central": 5}
    }
}

VALID_ZONES = list(ZONES.keys())

# Note: The depot is conceptually in the Central zone, distance 1 from Central itself, or we consider "depot" as a virtual zone for starting resources, with identical distances to Central zone.
DEPOT_DISTANCES = ZONES["zone_central"]["distances"]

HOSPITALS = {
    "hospital_a": {"zone": "zone_central", "capacity": 30, "processing_rate": 5},
    "hospital_b": {"zone": "zone_north", "capacity": 30, "processing_rate": 5},
    "hospital_c": {"zone": "zone_east", "capacity": 30, "processing_rate": 5}
}

TOTAL_STEPS = 25

RESOURCES = ["ambulance", "rescue_team", "supply_truck"]
ALL_LOCATIONS = VALID_ZONES + ["depot"]

DIFFICULTY_LEVELS = {
    "easy": {
        "active_zones": ["zone_central", "zone_north"],
        "resources": {
            "ambulance": 4,
            "rescue_team": 0,
            "supply_truck": 0
        },
        "comms_degradation_chance": 0.0,
        "road_collapse_chance": 0.0,
        "incident_rate_base": 1.0,
        "aftershock_chance": 0.0
    },
    "medium": {
        "active_zones": ["zone_central", "zone_north", "zone_south", "zone_east"],
        "resources": {
            "ambulance": 8,
            "rescue_team": 4,
            "supply_truck": 5
        },
        "comms_degradation_chance": 0.10,
        "road_collapse_chance": 0.02, # Some road damage events
        "incident_rate_base": 2.0,
        "aftershock_chance": 0.0
    },
    "hard": {
        "active_zones": ["zone_central", "zone_north", "zone_south", "zone_east", "zone_west", "zone_industrial"],
        "resources": {
            "ambulance": 8,
            "rescue_team": 4,
            "supply_truck": 5
        },
        "comms_degradation_chance": 0.20,
        "road_collapse_chance": 0.05,
        "incident_rate_base": 3.0,
        "aftershock_chance": 0.15 # ~every 5-8 timesteps
    }
}

COMMS_STATUSES = ["clear", "degraded", "dark"]
ACTION_TYPES = ["dispatch", "redirect", "request_info", "set_priority", "coordinate", "wait"]
