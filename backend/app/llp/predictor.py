"""
LLP — LARS Likelihood Predictor (v0)
====================================

Pre-operative estimate of the probability that a rectal-cancer patient will
develop *major* Low Anterior Resection Syndrome (LARS score >= 30) after
sphincter-preserving surgery.

WHAT THIS IS
------------
A transparent, literature-informed logistic model. It exists to (a) replace the
hard-coded mock calculator in the old front end with a real, auditable engine,
and (b) be built so its trustworthiness can be evaluated independently and at
arm's length — calibration, explainability, and fairness are first-class here,
not afterthoughts.

WHAT THIS IS NOT
----------------
It is NOT a validated clinical tool. The coefficients below are *provisional
priors* drawn from the direction and rough magnitude of published risk factors
(POLARS and 2020-2025 cohort studies). They have NOT been fit or calibrated on a
real patient cohort. Nothing here should be used for a clinical decision. The
whole point of the v0 -> v1 path is to re-fit and calibrate these on real
institutional outcome data (e.g. via a Mayo Clinic Platform collaboration).

Design so that v1 drops in cleanly:
  * every coefficient is named, documented, and centered on a reference profile
  * a `Calibrator` hook sits between raw log-odds and reported probability
  * per-feature contributions are exposed for explainability
  * the disputed sex effect is isolated, low-weight, and flagged, not hidden
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import exp
from typing import Optional


# --------------------------------------------------------------------------- #
# Inputs
# --------------------------------------------------------------------------- #
@dataclass
class RiskFactors:
    """Pre-operative inputs. Only a few are required; others improve the estimate."""
    # Required-ish
    anastomosis_height_cm: float          # height of anastomosis above anal verge (cm)
    neoadjuvant_radiotherapy: bool        # pre-op (chemo)radiotherapy
    total_mesorectal_excision: bool       # TME (vs partial mesorectal excision)
    defunctioning_stoma: bool             # temporary diverting ileostomy/stoma

    # Optional / minor
    age: Optional[float] = None           # years
    sex: Optional[str] = None             # "male" | "female" | None
    bmi: Optional[float] = None           # kg/m^2
    smoker: Optional[bool] = None
    diabetes: Optional[bool] = None

    def normalized_sex(self) -> Optional[str]:
        if self.sex is None:
            return None
        s = self.sex.strip().lower()
        if s in ("m", "male"):
            return "male"
        if s in ("f", "female"):
            return "female"
        return None


# --------------------------------------------------------------------------- #
# Calibration hook (identity in v0; isotonic/Platt drops in for v1)
# --------------------------------------------------------------------------- #
class Calibrator:
    """Maps raw model probability -> calibrated probability.

    v0 is the identity map. When real outcome data exist, fit an isotonic or
    Platt calibrator and load it here; the rest of the engine is unchanged.
    """

    def __init__(self, fitted: bool = False):
        self.fitted = fitted

    def transform(self, p: float) -> float:
        return p


# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #
# Reference profile: all boolean factors False, female, age 62, anastomosis 5 cm,
# BMI 25. At this reference the linear predictor equals INTERCEPT and the modelled
# baseline probability of major LARS is ~0.25. Every coefficient below is the
# log-odds change relative to this reference. See model_card.py for sources.
_INTERCEPT = -1.0986  # logit(0.25)

# Provisional log-odds coefficients (NOT fitted to data — priors only).
_COEF = {
    "anastomosis_per_cm_below_5": 0.20,   # lower anastomosis -> higher risk (strong, consistent)
    "neoadjuvant_radiotherapy": 0.70,     # ~OR 2.0 (strong, consistent)
    "total_mesorectal_excision": 0.60,    # TME vs partial (~OR 1.8)
    "defunctioning_stoma": 0.50,          # diverting stoma / delayed closure (~OR 1.65)
    "bmi_per_unit_over_25": 0.03,         # minor
    "age_per_year_from_62": -0.010,       # minor & uncertain (some studies: younger higher)
    "sex_male": 0.20,                     # DISPUTED direction/size — see model card; low weight
    "smoker": 0.20,                       # minor
    "diabetes": 0.10,                     # minor
}

# Clamp the anastomosis contribution so extreme heights don't dominate.
_ANASTOMOSIS_CLAMP = 0.80

# Provisional risk-band thresholds on probability (illustrative, not validated).
_BANDS = [(0.30, "Lower"), (0.60, "Intermediate"), (1.01, "Higher")]


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + exp(-z))
    ez = exp(z)
    return ez / (1.0 + ez)


@dataclass
class Contribution:
    factor: str
    detail: str
    log_odds: float

    @property
    def direction(self) -> str:
        if self.log_odds > 0.05:
            return "increases risk"
        if self.log_odds < -0.05:
            return "decreases risk"
        return "little effect"


@dataclass
class Prediction:
    probability: float                    # calibrated P(major LARS), 0-1
    risk_band: str                        # Lower | Intermediate | Higher
    contributions: list[Contribution]     # sorted, largest |effect| first
    confidence: str                       # qualitative — v0 is deliberately "low"
    caveat: str

    # ---- audiences ----------------------------------------------------------
    def clinician_view(self) -> dict:
        top = [
            {"factor": c.factor, "detail": c.detail,
             "effect": c.direction, "log_odds": round(c.log_odds, 3)}
            for c in self.contributions if abs(c.log_odds) > 0.05
        ]
        return {
            "probability_major_lars": round(self.probability, 3),
            "risk_band": self.risk_band,
            "confidence": self.confidence,
            "top_contributing_factors": top,
            "interpretation": (
                f"Estimated {round(self.probability*100)}% pre-operative probability of "
                f"major LARS (score >= 30). Use to support counselling and shared "
                f"decision-making, not as a determinant."
            ),
            "caveat": self.caveat,
        }

    def patient_view(self) -> dict:
        n = max(1, min(9, round(self.probability * 10)))
        return {
            "plain_language": (
                f"For people with a similar situation before surgery, roughly {n} in 10 "
                f"go on to have significant bowel changes (what doctors call major LARS) "
                f"in the first year. That also means about {10 - n} in 10 do not."
            ),
            "what_it_means": (
                "This is an estimate to help you and your care team plan ahead and set "
                "expectations — not a certainty, and not your destiny. Many bowel symptoms "
                "improve with time, and there are concrete things that help: pelvic-floor "
                "work, diet and timing strategies, and early, guided support."
            ),
            "caveat": self.caveat,
        }


class LLPModel:
    """Literature-informed pre-operative major-LARS probability model (v0)."""

    version = "0.1.0-literature"

    def __init__(self, calibrator: Optional[Calibrator] = None):
        self.calibrator = calibrator or Calibrator(fitted=False)

    # -- core ---------------------------------------------------------------- #
    def _contributions(self, rf: RiskFactors) -> list[Contribution]:
        out: list[Contribution] = []

        # Anastomosis height (strongest, most consistent predictor)
        raw = _COEF["anastomosis_per_cm_below_5"] * (5.0 - rf.anastomosis_height_cm)
        raw = max(-_ANASTOMOSIS_CLAMP, min(_ANASTOMOSIS_CLAMP, raw))
        out.append(Contribution(
            "Anastomosis height",
            f"{rf.anastomosis_height_cm:.1f} cm above anal verge", raw))

        if rf.neoadjuvant_radiotherapy:
            out.append(Contribution("Neoadjuvant radiotherapy", "received pre-op (chemo)RT",
                                    _COEF["neoadjuvant_radiotherapy"]))
        if rf.total_mesorectal_excision:
            out.append(Contribution("Total mesorectal excision", "TME (vs partial)",
                                    _COEF["total_mesorectal_excision"]))
        if rf.defunctioning_stoma:
            out.append(Contribution("Defunctioning stoma", "temporary diverting stoma",
                                    _COEF["defunctioning_stoma"]))

        if rf.bmi is not None and rf.bmi > 25:
            out.append(Contribution("BMI", f"{rf.bmi:.0f} kg/m²",
                                    _COEF["bmi_per_unit_over_25"] * min(rf.bmi - 25, 15)))
        if rf.age is not None:
            out.append(Contribution("Age", f"{rf.age:.0f} years (uncertain effect)",
                                    _COEF["age_per_year_from_62"] * (rf.age - 62)))
        if rf.normalized_sex() == "male":
            out.append(Contribution("Sex", "male — DISPUTED predictor, low weight",
                                    _COEF["sex_male"]))
        if rf.smoker:
            out.append(Contribution("Smoking", "current smoker", _COEF["smoker"]))
        if rf.diabetes:
            out.append(Contribution("Diabetes", "present", _COEF["diabetes"]))

        out.sort(key=lambda c: abs(c.log_odds), reverse=True)
        return out

    def predict(self, rf: RiskFactors) -> Prediction:
        contribs = self._contributions(rf)
        z = _INTERCEPT + sum(c.log_odds for c in contribs)
        p_raw = _sigmoid(z)
        p = self.calibrator.transform(p_raw)

        band = next(label for thr, label in _BANDS if p < thr)
        confidence = ("low — v0 uses literature-informed priors and is NOT calibrated "
                      "or locally validated")
        caveat = ("LLP v0 is an illustrative, literature-informed estimate. It has not "
                  "been trained or validated on real outcomes and must not be used for "
                  "clinical decisions. A calibrated, validated v1 requires institutional "
                  "pre-/post-operative LARS outcome data.")
        return Prediction(p, band, contribs, confidence, caveat)


if __name__ == "__main__":
    m = LLPModel()
    demo = RiskFactors(anastomosis_height_cm=2.0, neoadjuvant_radiotherapy=True,
                       total_mesorectal_excision=True, defunctioning_stoma=True,
                       age=48, sex="male", bmi=28, smoker=True)
    import json
    print(json.dumps(m.predict(demo).clinician_view(), indent=2))
