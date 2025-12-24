"""Regional Compliance API Routes.

Provides endpoints for region-specific compliance:
- India DPDP Act 2023
- EU AI Act
- UK GDPR
- Brazil LGPD
- Global compliance summary
"""
from fastapi import APIRouter, HTTPException, Depends, Request, Query
from fastapi.responses import JSONResponse
from typing import Optional
from datetime import datetime

compliance_router = APIRouter(prefix="/compliance", tags=["Compliance"])


# === Dependencies ===

def get_india_compliance(request: Request):
    """Get India DPDP compliance service."""
    return getattr(request.app.state, 'india_compliance', None)


def get_eu_compliance(request: Request):
    """Get EU AI Act compliance service."""
    return getattr(request.app.state, 'eu_compliance', None)


def get_regional_compliance(request: Request):
    """Get regional compliance service."""
    return getattr(request.app.state, 'regional_compliance', None)


# === Global Endpoints ===

@compliance_router.get("/regions")
async def list_supported_regions(
    regional=Depends(get_regional_compliance)
):
    """
    List all supported compliance regions.

    Returns regulations and implementation status for each region.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return {
        "regions": regional.get_supported_regions(),
        "total_regions": len(regional.get_supported_regions()),
        "retrieved_at": datetime.now().isoformat(),
    }


@compliance_router.get("/global")
async def get_global_compliance(
    regional=Depends(get_regional_compliance)
):
    """
    Get comprehensive global compliance report.

    Returns compliance status for all implemented regions,
    data localization matrix, and priority actions.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    try:
        report = regional.generate_global_compliance_report()
        return JSONResponse(content=report)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating global report: {str(e)}")


@compliance_router.get("/data-localization")
async def get_data_localization(
    regional=Depends(get_regional_compliance)
):
    """
    Get data localization requirements by region.

    Shows where data can be stored and transferred for each jurisdiction.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return regional.get_data_localization_matrix()


@compliance_router.get("/consent-requirements")
async def get_consent_requirements(
    regional=Depends(get_regional_compliance)
):
    """
    Get consent requirements by region.

    Shows consent type, language, and retention requirements per jurisdiction.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return regional.get_consent_requirements_by_region()


# === India DPDP Endpoints ===

@compliance_router.get("/india")
async def get_india_compliance_report(
    india=Depends(get_india_compliance)
):
    """
    Get India DPDP Act 2023 compliance report.

    Includes:
    - DPDP Act requirements
    - Telemedicine Practice Guidelines 2020
    - ICMR health data guidelines
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    try:
        return india.generate_compliance_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating India report: {str(e)}")


@compliance_router.post("/india/consent")
async def record_india_consent(
    data_principal_id: str,
    purpose: str,
    consent_text: str,
    language: str = "en",
    cross_border: bool = False,
    india=Depends(get_india_compliance)
):
    """
    Record consent per DPDP Act 2023 requirements.

    Consent must be explicit, informed, and specific.
    Language must be one of the 8th Schedule languages.
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    try:
        result = await india.record_consent(
            data_principal_id=data_principal_id,
            purpose=purpose,
            consent_text=consent_text,
            language=language,
            cross_border=cross_border,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error recording consent: {str(e)}")


@compliance_router.post("/india/consent/withdraw")
async def withdraw_india_consent(
    data_principal_id: str,
    consent_id: Optional[str] = None,
    purpose: Optional[str] = None,
    india=Depends(get_india_compliance)
):
    """
    Withdraw consent per DPDP Act Section 6(4).

    Withdrawal must be as easy as giving consent.
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    try:
        result = await india.withdraw_consent(
            data_principal_id=data_principal_id,
            consent_id=consent_id,
            purpose=purpose,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error withdrawing consent: {str(e)}")


@compliance_router.post("/india/data-principal-request")
async def submit_data_principal_request(
    data_principal_id: str,
    request_type: str = Query(..., description="access, correction, erasure, grievance, nomination"),
    details: Optional[str] = None,
    india=Depends(get_india_compliance)
):
    """
    Submit Data Principal rights request under DPDP.

    Supports:
    - access: Right to access information (Section 11)
    - correction: Right to correction (Section 12)
    - erasure: Right to erasure (Section 12)
    - grievance: Grievance redressal (Section 13)
    - nomination: Right to nominate (Section 14)
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    try:
        import json
        details_dict = json.loads(details) if details else None

        result = await india.handle_data_principal_request(
            data_principal_id=data_principal_id,
            request_type=request_type,
            details=details_dict,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@compliance_router.get("/india/data-localization")
async def check_india_data_localization(
    data_category: str = Query("sensitive", description="general, sensitive, critical"),
    target_country: str = Query(..., description="Country code for data transfer"),
    india=Depends(get_india_compliance)
):
    """
    Check if data transfer is allowed under DPDP localization rules.

    Critical data must stay in India.
    Sensitive data (health) can be transferred with consent.
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    return india.check_data_localization(data_category, target_country)


@compliance_router.get("/india/telemedicine")
async def get_telemedicine_compliance(
    india=Depends(get_india_compliance)
):
    """
    Get Telemedicine Practice Guidelines 2020 compliance status.
    """
    if not india:
        raise HTTPException(status_code=503, detail="India compliance service not initialized")

    return india.get_telemedicine_compliance()


# === EU AI Act Endpoints ===

@compliance_router.get("/eu")
async def get_eu_compliance_report(
    eu=Depends(get_eu_compliance)
):
    """
    Get EU AI Act compliance report.

    Includes:
    - Risk classification
    - Transparency requirements
    - Human oversight
    - Technical documentation
    - Post-market monitoring
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    try:
        return eu.generate_compliance_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating EU report: {str(e)}")


@compliance_router.get("/eu/risk-classification")
async def get_eu_risk_classification(
    eu=Depends(get_eu_compliance)
):
    """
    Get AI system risk classification under EU AI Act.

    DeLARSify is classified as HIGH-RISK (Healthcare AI).
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    return eu.get_risk_classification()


@compliance_router.get("/eu/transparency")
async def get_eu_transparency_requirements(
    eu=Depends(get_eu_compliance)
):
    """
    Get transparency requirements per EU AI Act Article 13 & 52.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    return eu.get_transparency_requirements()


@compliance_router.get("/eu/human-oversight")
async def get_eu_human_oversight(
    eu=Depends(get_eu_compliance)
):
    """
    Get human oversight requirements per EU AI Act Article 14.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    return eu.get_human_oversight_requirements()


@compliance_router.get("/eu/technical-documentation")
async def get_eu_technical_documentation(
    eu=Depends(get_eu_compliance)
):
    """
    Get technical documentation requirements per EU AI Act Article 11.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    return eu.get_technical_documentation()


@compliance_router.post("/eu/conformity-assessment")
async def perform_eu_conformity_assessment(
    eu=Depends(get_eu_compliance)
):
    """
    Perform self-conformity assessment per EU AI Act Article 43.

    Returns compliance status and gaps for each requirement.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    try:
        result = await eu.perform_conformity_assessment()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error performing assessment: {str(e)}")


@compliance_router.post("/eu/incident")
async def report_eu_incident(
    incident_type: str,
    description: str,
    affected_persons: int,
    severity: str = Query(..., description="low, medium, high, critical"),
    eu=Depends(get_eu_compliance)
):
    """
    Report serious incident per EU AI Act Article 62.

    Serious incidents must be reported to market surveillance authority.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    try:
        result = await eu.report_incident(
            incident_type=incident_type,
            description=description,
            affected_persons=affected_persons,
            severity=severity,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reporting incident: {str(e)}")


@compliance_router.get("/eu/gpai")
async def get_eu_gpai_requirements(
    eu=Depends(get_eu_compliance)
):
    """
    Get General Purpose AI (foundation model) requirements.
    """
    if not eu:
        raise HTTPException(status_code=503, detail="EU compliance service not initialized")

    return eu.get_foundation_model_requirements()


# === UK GDPR Endpoints ===

@compliance_router.get("/uk")
async def get_uk_compliance_report(
    regional=Depends(get_regional_compliance)
):
    """
    Get UK GDPR / DPA 2018 compliance report.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return regional.uk.generate_report()


# === Brazil LGPD Endpoints ===

@compliance_router.get("/brazil")
async def get_brazil_compliance_report(
    regional=Depends(get_regional_compliance)
):
    """
    Get Brazil LGPD compliance report.
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return regional.brazil.generate_report()


# === USA Endpoints ===

@compliance_router.get("/usa")
async def get_usa_compliance_report(
    regional=Depends(get_regional_compliance)
):
    """
    Get USA compliance report (HIPAA + state laws).
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    return regional.get_region_compliance("usa")


# === Generic Region Endpoint ===

@compliance_router.get("/{region}")
async def get_region_compliance_report(
    region: str,
    regional=Depends(get_regional_compliance)
):
    """
    Get compliance report for any supported region.

    Supported regions: india, eu, uk, brazil, usa, australia, japan, uae
    """
    if not regional:
        raise HTTPException(status_code=503, detail="Regional compliance service not initialized")

    result = regional.get_region_compliance(region)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result
