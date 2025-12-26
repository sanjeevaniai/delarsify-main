"""Governance API Routes for METRIS Integration.

Exposes governance scoring, compliance manifests, and
audit data for external governance platforms.
"""
from fastapi import APIRouter, HTTPException, Depends, Request, Query
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional
from datetime import datetime
import json
import io

governance_router = APIRouter(prefix="/governance", tags=["Governance"])


# === Dependencies ===

def get_governance_scorer(request: Request):
    """Get governance scorer from app state."""
    return getattr(request.app.state, 'governance_scorer', None)


def get_fairness_monitor(request: Request):
    """Get fairness monitor from app state."""
    return getattr(request.app.state, 'fairness_monitor', None)


def get_model_cards(request: Request):
    """Get model cards from app state."""
    return getattr(request.app.state, 'model_cards', None)


def get_manifest_service(request: Request):
    """Get compliance manifest service from app state."""
    return getattr(request.app.state, 'manifest_service', None)


def get_audit_logger(request: Request):
    """Get audit logger from app state."""
    return getattr(request.app.state, 'audit_logger', None)


def get_gdpr_service(request: Request):
    """Get GDPR compliance service from app state."""
    return getattr(request.app.state, 'gdpr_service', None)


# === Governance Score Endpoints ===

@governance_router.get("/score")
async def get_governance_score(
    run_checks: bool = Query(True, description="Run automated checks before scoring"),
    scorer=Depends(get_governance_scorer)
):
    """
    Get AI governance score for METRIS integration.

    Returns a comprehensive governance score across 6 categories:
    - Transparency (15%)
    - Privacy (20%)
    - Security (20%)
    - Accountability (15%)
    - Fairness (15%)
    - Compliance (15%)

    The overall score is weighted and converted to a letter grade (A-F).
    """
    if not scorer:
        raise HTTPException(status_code=503, detail="Governance scorer not initialized")

    try:
        if run_checks:
            checks = scorer.run_automated_checks()
        else:
            # Use cached/default checks
            checks = {}

        report = scorer.generate_report(checks)
        return JSONResponse(content=json.loads(scorer.to_json(report)))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating governance score: {str(e)}")


@governance_router.get("/score/category/{category}")
async def get_category_score(
    category: str,
    scorer=Depends(get_governance_scorer)
):
    """
    Get governance score for a specific category.

    Valid categories: transparency, privacy, security, accountability, fairness, compliance
    """
    valid_categories = ["transparency", "privacy", "security", "accountability", "fairness", "compliance"]

    if category not in valid_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Must be one of: {', '.join(valid_categories)}"
        )

    if not scorer:
        raise HTTPException(status_code=503, detail="Governance scorer not initialized")

    try:
        checks = scorer.run_automated_checks()
        category_checks = checks.get(category, {})

        # Call the appropriate scoring method
        score_methods = {
            "transparency": scorer.score_transparency,
            "privacy": scorer.score_privacy,
            "security": scorer.score_security,
            "accountability": scorer.score_accountability,
            "fairness": scorer.score_fairness,
            "compliance": scorer.score_compliance,
        }

        category_score = score_methods[category](category_checks)

        return {
            "category": category_score.category,
            "score": category_score.score,
            "max_score": category_score.max_score,
            "percentage": round((category_score.score / category_score.max_score) * 100, 1),
            "weight": category_score.weight,
            "findings": category_score.findings,
            "recommendations": category_score.recommendations,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating category score: {str(e)}")


# === Fairness Endpoints ===

@governance_router.get("/fairness")
async def get_fairness_report(
    monitor=Depends(get_fairness_monitor)
):
    """
    Get fairness metrics and bias detection report.

    Returns:
    - Overall fairness score
    - Metrics by demographic category
    - Detected bias incidents
    - Recommendations
    """
    if not monitor:
        raise HTTPException(status_code=503, detail="Fairness monitor not initialized")

    try:
        report = monitor.generate_fairness_report()
        return JSONResponse(content=report)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating fairness report: {str(e)}")


@governance_router.get("/fairness/category/{category}")
async def get_fairness_by_category(
    category: str,
    monitor=Depends(get_fairness_monitor)
):
    """
    Get fairness metrics for a specific demographic category.

    Common categories: age_group, language, region, gender
    """
    if not monitor:
        raise HTTPException(status_code=503, detail="Fairness monitor not initialized")

    try:
        from dataclasses import asdict
        metrics = monitor.calculate_fairness_metrics(category)

        return {
            "category": metrics.category,
            "demographic_parity": metrics.demographic_parity,
            "equalized_odds": metrics.equalized_odds,
            "disparate_impact_ratio": metrics.disparate_impact_ratio,
            "confidence_gap": metrics.confidence_gap,
            "response_quality_gap": metrics.response_quality_gap,
            "groups": [
                {
                    "value": g.value,
                    "sample_size": g.sample_size,
                    "avg_confidence": g.avg_confidence,
                    "error_rate": g.error_rate,
                    "avg_sources_cited": g.avg_sources_cited,
                }
                for g in metrics.groups
            ],
            "timestamp": metrics.timestamp,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating fairness metrics: {str(e)}")


# === Model Cards Endpoints ===

@governance_router.get("/model-cards")
async def get_all_model_cards(
    cards=Depends(get_model_cards)
):
    """
    Get model cards for all AI components.

    Model cards provide transparency about:
    - Model architecture and capabilities
    - Intended use and limitations
    - Training data sources
    - Bias evaluations
    - Performance metrics
    """
    if not cards:
        raise HTTPException(status_code=503, detail="Model cards not initialized")

    try:
        return {
            "model_cards": [
                json.loads(card.to_json())
                for card in cards.values()
            ],
            "total_models": len(cards),
            "generated_at": datetime.now().isoformat(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model cards: {str(e)}")


@governance_router.get("/model-cards/{model_id}")
async def get_model_card(
    model_id: str,
    cards=Depends(get_model_cards)
):
    """
    Get model card for a specific AI component.
    """
    if not cards:
        raise HTTPException(status_code=503, detail="Model cards not initialized")

    if model_id not in cards:
        raise HTTPException(status_code=404, detail=f"Model card not found: {model_id}")

    try:
        return JSONResponse(content=json.loads(cards[model_id].to_json()))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model card: {str(e)}")


# === Compliance Manifest Endpoints ===

@governance_router.get("/manifest")
async def get_compliance_manifest(
    service=Depends(get_manifest_service)
):
    """
    Get compliance document manifest for METRIS.

    Returns:
    - System info and risk level
    - All compliance documents with status
    - Monitoring endpoints for real-time data
    - GitHub scan targets for automated audits
    """
    if not service:
        raise HTTPException(status_code=503, detail="Manifest service not initialized")

    try:
        return JSONResponse(content=service.get_manifest())

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving manifest: {str(e)}")


@governance_router.get("/manifest/missing")
async def get_missing_documents(
    service=Depends(get_manifest_service)
):
    """
    Get list of missing or pending compliance documents.
    """
    if not service:
        raise HTTPException(status_code=503, detail="Manifest service not initialized")

    try:
        missing = service.get_missing_documents()
        return {
            "missing_documents": missing,
            "total_missing": len(missing),
            "generated_at": datetime.now().isoformat(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving missing documents: {str(e)}")


@governance_router.get("/manifest/summary")
async def get_manifest_summary(
    service=Depends(get_manifest_service)
):
    """
    Get summary of compliance document status.
    """
    if not service:
        raise HTTPException(status_code=503, detail="Manifest service not initialized")

    try:
        return JSONResponse(content=service.get_summary())

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving summary: {str(e)}")


# === Audit Export Endpoints ===

@governance_router.get("/audit/export")
async def export_audit_logs(
    start_date: Optional[str] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date (ISO format)"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    format: str = Query("json", description="Export format: json or jsonl"),
    logger=Depends(get_audit_logger)
):
    """
    Export audit logs for compliance review.

    Supports filtering by date range, event type, and user.
    Returns logs in JSON or JSONL format.
    """
    if not logger:
        raise HTTPException(status_code=503, detail="Audit logger not initialized")

    try:
        # Get logs with filters
        logs = await logger.export_logs(
            start_date=start_date,
            end_date=end_date,
            event_type=event_type,
            user_id=user_id
        )

        if format == "jsonl":
            # Stream as JSONL
            def generate():
                for log in logs:
                    yield json.dumps(log) + "\n"

            return StreamingResponse(
                generate(),
                media_type="application/x-ndjson",
                headers={"Content-Disposition": "attachment; filename=audit_logs.jsonl"}
            )
        else:
            return {
                "logs": logs,
                "total": len(logs),
                "filters": {
                    "start_date": start_date,
                    "end_date": end_date,
                    "event_type": event_type,
                    "user_id": user_id,
                },
                "exported_at": datetime.now().isoformat(),
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting audit logs: {str(e)}")


# === GDPR Compliance Endpoints ===

@governance_router.post("/gdpr/consent")
async def record_consent(
    user_id: str,
    consent_type: str,
    granted: bool,
    gdpr=Depends(get_gdpr_service)
):
    """
    Record user consent for GDPR compliance.

    Consent types:
    - data_processing: General data processing
    - analytics: Usage analytics
    - marketing: Marketing communications
    - research: Research data usage
    """
    if not gdpr:
        raise HTTPException(status_code=503, detail="GDPR service not initialized")

    try:
        result = await gdpr.record_consent(
            user_id=user_id,
            consent_type=consent_type,
            granted=granted
        )
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error recording consent: {str(e)}")


@governance_router.get("/gdpr/consent/{user_id}")
async def get_user_consents(
    user_id: str,
    gdpr=Depends(get_gdpr_service)
):
    """
    Get all consent records for a user.
    """
    if not gdpr:
        raise HTTPException(status_code=503, detail="GDPR service not initialized")

    try:
        consents = await gdpr.get_consents(user_id)
        return {
            "user_id": user_id,
            "consents": consents,
            "retrieved_at": datetime.now().isoformat(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving consents: {str(e)}")


@governance_router.post("/gdpr/deletion-request")
async def request_data_deletion(
    user_id: str,
    reason: Optional[str] = None,
    gdpr=Depends(get_gdpr_service),
    logger=Depends(get_audit_logger)
):
    """
    Request deletion of user data (Right to Erasure).

    This will:
    1. Log the deletion request
    2. Queue data for deletion
    3. Return confirmation with timeline
    """
    if not gdpr:
        raise HTTPException(status_code=503, detail="GDPR service not initialized")

    try:
        result = await gdpr.request_deletion(user_id, reason)

        # Log the request
        if logger:
            await logger.log_event(
                event_type="GDPR_DELETION_REQUEST",
                user_id=user_id,
                details={"reason": reason, "request_id": result.get("request_id")}
            )

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing deletion request: {str(e)}")


@governance_router.get("/gdpr/deletion-status/{request_id}")
async def get_deletion_status(
    request_id: str,
    gdpr=Depends(get_gdpr_service)
):
    """
    Check status of a deletion request.
    """
    if not gdpr:
        raise HTTPException(status_code=503, detail="GDPR service not initialized")

    try:
        status = await gdpr.get_deletion_status(request_id)
        return status

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving deletion status: {str(e)}")


@governance_router.get("/gdpr/export/{user_id}")
async def export_user_data(
    user_id: str,
    format: str = Query("json", description="Export format: json or zip"),
    gdpr=Depends(get_gdpr_service),
    logger=Depends(get_audit_logger)
):
    """
    Export all user data (Right to Data Portability).

    Returns all data associated with the user in a portable format.
    """
    if not gdpr:
        raise HTTPException(status_code=503, detail="GDPR service not initialized")

    try:
        # Log the export request
        if logger:
            await logger.log_event(
                event_type="GDPR_DATA_EXPORT",
                user_id=user_id,
                details={"format": format}
            )

        data = await gdpr.export_user_data(user_id)

        if format == "zip":
            # Create ZIP file with all data
            import zipfile

            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("user_data.json", json.dumps(data, indent=2))
                zf.writestr("export_metadata.json", json.dumps({
                    "user_id": user_id,
                    "exported_at": datetime.now().isoformat(),
                    "format_version": "1.0",
                }))

            buffer.seek(0)
            return StreamingResponse(
                buffer,
                media_type="application/zip",
                headers={"Content-Disposition": f"attachment; filename=user_data_{user_id}.zip"}
            )
        else:
            return {
                "user_id": user_id,
                "data": data,
                "exported_at": datetime.now().isoformat(),
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting user data: {str(e)}")


# === METRIS Integration Summary ===

@governance_router.get("/metris-summary")
async def get_metris_summary(
    scorer=Depends(get_governance_scorer),
    monitor=Depends(get_fairness_monitor),
    service=Depends(get_manifest_service)
):
    """
    Get a comprehensive summary for METRIS integration.

    This is the primary endpoint METRIS should call to get
    a complete governance snapshot of the system.
    """
    try:
        summary = {
            "system": {
                "name": "DeLARSify",
                "version": "1.0.0",
                "type": "Healthcare AI Platform",
                "risk_level": "High",
                "snapshot_at": datetime.now().isoformat(),
            },
            "governance_score": None,
            "fairness_score": None,
            "compliance_status": None,
            "endpoints": {
                "governance_score": "/api/governance/score",
                "fairness_report": "/api/governance/fairness",
                "model_cards": "/api/governance/model-cards",
                "compliance_manifest": "/api/governance/manifest",
                "audit_export": "/api/governance/audit/export",
                "gdpr_consent": "/api/governance/gdpr/consent",
                "gdpr_deletion": "/api/governance/gdpr/deletion-request",
                "gdpr_export": "/api/governance/gdpr/export/{user_id}",
            },
        }

        # Get governance score
        if scorer:
            checks = scorer.run_automated_checks()
            report = scorer.generate_report(checks)
            summary["governance_score"] = {
                "overall": report.overall_score,
                "grade": report.grade,
                "categories": {
                    cat.category: round((cat.score / cat.max_score) * 100, 1)
                    for cat in report.categories
                },
            }

        # Get fairness score
        if monitor:
            fairness = monitor.generate_fairness_report()
            summary["fairness_score"] = fairness.get("overall_fairness_score", 0)

        # Get compliance status
        if service:
            manifest_summary = service.get_summary()
            summary["compliance_status"] = {
                "completeness": manifest_summary.get("completeness_percentage", 0),
                "documents_available": manifest_summary.get("available", 0),
                "documents_pending": manifest_summary.get("pending", 0),
            }

        return JSONResponse(content=summary)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating METRIS summary: {str(e)}")
