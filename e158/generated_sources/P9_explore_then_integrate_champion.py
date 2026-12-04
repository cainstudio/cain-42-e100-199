"""CAIN-42 E158 Research Procedure Source Artifact: P9_explore_then_integrate_champion
Parent SHA-256: 3c59eb029ba567e2acba511e0daf29f862223255a2df9f8fb932cb9a6bea3f3f
Rationale: Selected by P9_explore_then_integrate on held=realdata val_gain=0.25786
"""
GENOME = {"acq": "ucb", "crn": 1, "design": 0, "final": "shrunk", "init": 0.1, "inten": 0.25, "kappa": 1.0, "lam": 0.5, "ls": 0.12, "race": 0.0, "reps": 3}

def get_genome():
    return dict(GENOME)

def select_strategy(domain_stats=None):
    g = dict(GENOME)
    return {
        "init_fraction": g["init"],
        "space_filling_design": bool(g["design"]),
        "acquisition": g["acq"],
        "lengthscale": g["ls"],
        "exploration_kappa": g["kappa"],
        "replications": g["reps"],
        "intensification_prob": g["inten"],
        "final_estimator": g["final"],
        "common_random_numbers": bool(g["crn"]),
        "racing_fraction": g["race"],
        "ridge_lambda": g["lam"],
    }
