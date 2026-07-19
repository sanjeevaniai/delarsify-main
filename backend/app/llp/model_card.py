"""
LLP v0 — Model Card
===================

Follows the spirit of Google's Model Card format. This is the document an
independent, arm's-length trust evaluation reads first, and the document a
clinical reviewer (e.g. Mayo Clinic Platform) will expect. It is deliberately
candid about limitations.
"""

MODEL_CARD = {
    "name": "LARS Likelihood Predictor (LLP)",
    "version": "0.1.0-literature",
    "owner": "SANJEEVANI AI — DeLARSify",
    "date": "2026-07",
    "intended_use": {
        "purpose": (
            "Pre-operative estimate of the probability of MAJOR Low Anterior Resection "
            "Syndrome (LARS score >= 30) after sphincter-preserving rectal cancer surgery, "
            "to support clinician counselling and patient/family expectation-setting."
        ),
        "users": ["Colorectal surgeons", "Colorectal/GI nurse navigators",
                  "Patients and families (via a plain-language view)"],
        "out_of_scope": [
            "Any clinical decision-making or treatment selection",
            "Post-operative diagnosis or management",
            "Use as a validated or regulatory-grade instrument",
        ],
    },
    "inputs": [
        "Anastomosis height above anal verge (cm)",
        "Neoadjuvant (chemo)radiotherapy (yes/no)",
        "Total mesorectal excision vs partial (yes/no)",
        "Defunctioning/diverting stoma (yes/no)",
        "Age, sex, BMI, smoking, diabetes (optional, minor weight)",
    ],
    "output": {
        "primary": "Calibrated probability of major LARS (0-1)",
        "secondary": ["Risk band (Lower/Intermediate/Higher)",
                      "Per-factor contributions (log-odds)",
                      "Qualitative confidence"],
    },
    "methodology": {
        "type": "Logistic (log-odds) model with a pluggable calibrator",
        "coefficients": (
            "PROVISIONAL PRIORS. Not fitted to data. Directions and rough magnitudes are "
            "informed by published risk factors; they are placeholders until re-fit on real "
            "outcomes."
        ),
        "reference_profile": "Female, age 62, anastomosis 5 cm, BMI 25, no RT/TME/stoma; "
                             "modelled baseline major-LARS probability ~0.25.",
        "evidence_base": [
            "Battersby et al. 2016 — POLARS nomogram (age, sex, TME/PME, tumour height, "
            "stoma, radiotherapy).",
            "Multiple 2020-2025 cohorts — low anastomosis/tumour height, neoadjuvant "
            "radiotherapy, TME, defunctioning stoma associated with higher LARS.",
            "2025 observational cohort — logistic model AUC ~0.70 ('acceptable'); "
            "external validations find POLARS under-predicts MAJOR LARS.",
        ],
    },
    "limitations": [
        "NOT trained, calibrated, or validated on real patient outcomes.",
        "Coefficients are priors; absolute probabilities are illustrative, not reliable.",
        "Risk-band thresholds are provisional and not validated.",
        "Confidence is reported as 'low' by design for every v0 prediction.",
    ],
    "fairness_notes": {
        "sex_effect": (
            "The direction and size of the sex effect is genuinely DISPUTED in the "
            "literature: some 2025 cohorts find male sex the strongest predictor, while "
            "POLARS and others weight female sex. v0 therefore uses a small, explicitly "
            "flagged sex term and treats it as the #1 parameter to re-learn from local "
            "data. Subgroup calibration by sex, age, and BMI is a required v1 check."
        ),
    },
    "path_to_v1": [
        "Obtain institutional pre-op features + follow-up LARS scores (e.g. via a Mayo "
        "Clinic Platform collaboration).",
        "Re-fit coefficients; add regularisation and internal/external validation (AUC, "
        "Brier score).",
        "Fit the Calibrator (isotonic/Platt); report a calibration curve.",
        "Submit to independent, arm's-length trust evaluation: calibration, "
        "discrimination vs POLARS, subgroup fairness, drift, explainability "
        "completeness.",
    ],
    "independent_evaluation_hooks": {
        "calibration": "Calibrator interface in predictor.py (identity in v0).",
        "explainability": "Per-feature log-odds contributions exposed on every prediction.",
        "provenance": "This model card; versioned coefficients.",
    },
}


def to_markdown() -> str:
    mc = MODEL_CARD
    L = [f"# Model Card — {mc['name']} ({mc['version']})",
         f"*Owner:* {mc['owner']}  *Date:* {mc['date']}", "",
         "## Intended use", mc["intended_use"]["purpose"],
         "", "**Users:** " + ", ".join(mc["intended_use"]["users"]),
         "", "**Out of scope:**"]
    L += [f"- {x}" for x in mc["intended_use"]["out_of_scope"]]
    L += ["", "## Inputs"] + [f"- {x}" for x in mc["inputs"]]
    L += ["", "## Output",
          f"- **Primary:** {mc['output']['primary']}"]
    L += [f"- {x}" for x in mc["output"]["secondary"]]
    L += ["", "## Methodology",
          f"- **Type:** {mc['methodology']['type']}",
          f"- **Coefficients:** {mc['methodology']['coefficients']}",
          f"- **Reference profile:** {mc['methodology']['reference_profile']}",
          "- **Evidence base:**"]
    L += [f"  - {x}" for x in mc["methodology"]["evidence_base"]]
    L += ["", "## Limitations"] + [f"- {x}" for x in mc["limitations"]]
    L += ["", "## Fairness notes", mc["fairness_notes"]["sex_effect"]]
    L += ["", "## Path to v1"] + [f"- {x}" for x in mc["path_to_v1"]]
    return "\n".join(L)


if __name__ == "__main__":
    print(to_markdown())
