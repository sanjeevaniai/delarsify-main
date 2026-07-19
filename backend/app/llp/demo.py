"""Run three representative pre-op profiles through LLP v0 and print both views."""
import json
from .predictor import LLPModel, RiskFactors

PROFILES = {
    "High risk — very low tumour, chemoRT, TME, stoma": RiskFactors(
        anastomosis_height_cm=2.0, neoadjuvant_radiotherapy=True,
        total_mesorectal_excision=True, defunctioning_stoma=True,
        age=48, sex="male", bmi=28, smoker=True),
    "Intermediate — low anastomosis, chemoRT, TME": RiskFactors(
        anastomosis_height_cm=4.0, neoadjuvant_radiotherapy=True,
        total_mesorectal_excision=True, defunctioning_stoma=False,
        age=60, sex="female", bmi=26),
    "Lower risk — upper rectum, no RT, partial, no stoma": RiskFactors(
        anastomosis_height_cm=9.0, neoadjuvant_radiotherapy=False,
        total_mesorectal_excision=False, defunctioning_stoma=False,
        age=70, sex="female", bmi=24),
}


def main():
    m = LLPModel()
    for name, rf in PROFILES.items():
        p = m.predict(rf)
        print("=" * 78)
        print(name)
        print("-" * 78)
        cv = p.clinician_view()
        print(f"  P(major LARS) = {cv['probability_major_lars']}  "
              f"band = {cv['risk_band']}  confidence = low")
        print("  drivers:", ", ".join(
            f"{c['factor']}({c['log_odds']:+})" for c in cv["top_contributing_factors"]))
        print("  patient:", p.patient_view()["plain_language"])
    print("=" * 78)


if __name__ == "__main__":
    main()
