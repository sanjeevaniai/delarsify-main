# Model Card — LARS Likelihood Predictor (LLP) (0.1.0-literature)
*Owner:* SANJEEVANI AI — DeLARSify  *Date:* 2026-07

## Intended use
Pre-operative estimate of the probability of MAJOR Low Anterior Resection Syndrome (LARS score >= 30) after sphincter-preserving rectal cancer surgery, to support clinician counselling and patient/family expectation-setting.

**Users:** Colorectal surgeons, Colorectal/GI nurse navigators, Patients and families (via a plain-language view)

**Out of scope:**
- Any clinical decision-making or treatment selection
- Post-operative diagnosis or management
- Use as a validated or regulatory-grade instrument

## Inputs
- Anastomosis height above anal verge (cm)
- Neoadjuvant (chemo)radiotherapy (yes/no)
- Total mesorectal excision vs partial (yes/no)
- Defunctioning/diverting stoma (yes/no)
- Age, sex, BMI, smoking, diabetes (optional, minor weight)

## Output
- **Primary:** Calibrated probability of major LARS (0-1)
- Risk band (Lower/Intermediate/Higher)
- Per-factor contributions (log-odds)
- Qualitative confidence

## Methodology
- **Type:** Logistic (log-odds) model with a pluggable calibrator
- **Coefficients:** PROVISIONAL PRIORS. Not fitted to data. Directions and rough magnitudes are informed by published risk factors; they are placeholders until re-fit on real outcomes.
- **Reference profile:** Female, age 62, anastomosis 5 cm, BMI 25, no RT/TME/stoma; modelled baseline major-LARS probability ~0.25.
- **Evidence base:**
  - Battersby et al. 2016 — POLARS nomogram (age, sex, TME/PME, tumour height, stoma, radiotherapy).
  - Multiple 2020-2025 cohorts — low anastomosis/tumour height, neoadjuvant radiotherapy, TME, defunctioning stoma associated with higher LARS.
  - 2025 observational cohort — logistic model AUC ~0.70 ('acceptable'); external validations find POLARS under-predicts MAJOR LARS.

## Limitations
- NOT trained, calibrated, or validated on real patient outcomes.
- Coefficients are priors; absolute probabilities are illustrative, not reliable.
- Risk-band thresholds are provisional and not validated.
- Confidence is reported as 'low' by design for every v0 prediction.

## Fairness notes
The direction and size of the sex effect is genuinely DISPUTED in the literature: some 2025 cohorts find male sex the strongest predictor, while POLARS and others weight female sex. v0 therefore uses a small, explicitly flagged sex term and treats it as the #1 parameter to re-learn from local data. Subgroup calibration by sex, age, and BMI is a required v1 check.

## Path to v1
- Obtain institutional pre-op features + follow-up LARS scores (e.g. via a Mayo Clinic Platform collaboration).
- Re-fit coefficients; add regularisation and internal/external validation (AUC, Brier score).
- Fit the Calibrator (isotonic/Platt); report a calibration curve.
- Submit to independent, arm's-length trust evaluation: calibration, discrimination vs POLARS, subgroup fairness, drift, explainability completeness.
