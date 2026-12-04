"""CAIN-42 E158 Research Procedure Source Artifact: G3_branch
Parent SHA-256: cb633846e59f92ba633c04d6ef7b2cc1e9dce610d73faee81f4a2551adfc874f
Rationale: Gen 3 via P1_diagnostic accepted=False
"""
GENOME = {"acq": "ucb", "crn": 1, "design": 1, "final": "shrunk", "init": 0.25, "inten": 0.25, "kappa": 1.0, "lam": 0.5, "ls": 0.25, "race": 0.5, "reps": 1}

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
