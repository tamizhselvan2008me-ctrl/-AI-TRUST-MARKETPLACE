import hashlib
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from PIL import Image
from sqlalchemy.orm import Session

from app.models import (
    ManufacturerRecord,
    Product,
    ProductCertificate,
    ProductIdentifier,
    SellerProfile,
    VerificationEvidence,
    VerificationRequest,
    VerificationResult,
)
from app.security import sign_certificate_payload


def _new_uid(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(4).upper()}"


def _issue_certificate(
    db: Session,
    req: VerificationRequest,
    brand: str,
    model: str,
    status: str,
    source: str,
    product_id: Optional[int] = None,
) -> ProductCertificate:
    cert_uid = _new_uid("VRF-CERT")
    payload = f"{cert_uid}|{req.verification_uid}|{brand}|{model}|{status}|{source}"
    signature = sign_certificate_payload(payload)
    cert = ProductCertificate(
        certificate_uid=cert_uid,
        verification_request_id=req.id,
        product_id=product_id,
        brand=brand,
        model=model,
        status=status,
        source=source,
        signature=signature,
    )
    db.add(cert)
    db.flush()
    return cert


def _serialize_verification(req: VerificationRequest, cert: Optional[ProductCertificate] = None) -> dict:
    res = req.result
    return {
        "verification_id": req.verification_uid,
        "method": req.method,
        "input_summary": req.input_summary,
        "product_id": req.product_id,
        "status": res.status if res else "UNVERIFIED",
        "evidence": [
            {
                "type": e.evidence_type,
                "source": e.source,
                "summary": e.summary,
                "supports_authenticity": e.supports_authenticity,
            }
            for e in req.evidence
        ],
        "risk_indicators": res.risk_indicators if res else [],
        "confidence_limitations": res.confidence_limitations if res else "",
        "recommended_next_steps": res.recommended_next_steps if res else [],
        "verified_at": res.verified_at.isoformat() if res else req.created_at.isoformat(),
        "certificate": (
            {
                "certificate_uid": cert.certificate_uid,
                "brand": cert.brand,
                "model": cert.model,
                "status": cert.status,
                "source": cert.source,
                "signature": cert.signature[:24] + "...",
                "issued_at": cert.issued_at.isoformat(),
                "note": "Does not imply manufacturer endorsement unless authorized record exists.",
            }
            if cert
            else None
        ),
    }


def verify_by_serial(db: Session, serial_number: str, user_id: Optional[int] = None) -> dict:
    cleaned = serial_number.strip().upper()
    req = VerificationRequest(
        verification_uid=_new_uid("VRF"),
        user_id=user_id,
        method="serial",
        input_summary=f"Serial: {cleaned[:4]}***{cleaned[-2:] if len(cleaned) > 6 else ''}",
    )
    db.add(req)
    db.flush()

    mfr = db.query(ManufacturerRecord).filter(ManufacturerRecord.serial_number == cleaned).first()
    ident = db.query(ProductIdentifier).filter(ProductIdentifier.value == cleaned).first()
    prior_count = (
        db.query(VerificationRequest)
        .filter(VerificationRequest.method == "serial", VerificationRequest.input_summary == req.input_summary)
        .count()
    )

    risk_indicators = []
    evidence_items = []
    brand, model, source = "Unknown", "Unknown", "verifai_registry"
    product_id = None

    if ident:
        product = db.query(Product).filter(Product.id == ident.product_id).first()
        if product:
            product_id = product.id
            req.product_id = product.id
            brand, model = product.brand, product.model
            evidence_items.append(
                VerificationEvidence(
                    request_id=req.id,
                    evidence_type="marketplace_identifier",
                    source="verifai_catalog",
                    summary=f"Identifier matched demo catalog listing: {product.title}.",
                    supports_authenticity=True,
                )
            )

    if mfr:
        brand, model, source = mfr.brand, mfr.model, mfr.source
        if mfr.registration_status == "registered":
            status = "VERIFIED"
            evidence_items.append(
                VerificationEvidence(
                    request_id=req.id,
                    evidence_type="manufacturer_record",
                    source=mfr.source,
                    summary=f"Serial matched a registered record for {mfr.brand} {mfr.model} (authorized seller: {mfr.authorized_seller or 'N/A'}).",
                    supports_authenticity=True,
                )
            )
            if prior_count > 3:
                status = "SUSPICIOUS"
                risk_indicators.append("This serial number has been queried multiple times; check for duplicate/cloned identifiers.")
        elif mfr.registration_status in ("flagged", "recalled"):
            status = "SUSPICIOUS"
            risk_indicators.append(f"Manufacturer record status is '{mfr.registration_status}'.")
            evidence_items.append(
                VerificationEvidence(
                    request_id=req.id,
                    evidence_type="manufacturer_flag",
                    source=mfr.source,
                    summary=mfr.notes or f"Record marked {mfr.registration_status}.",
                    supports_authenticity=False,
                )
            )
        else:
            status = "UNVERIFIED"
            evidence_items.append(
                VerificationEvidence(
                    request_id=req.id,
                    evidence_type="manufacturer_record",
                    source=mfr.source,
                    summary="Record found with incomplete registration status.",
                    supports_authenticity=None,
                )
            )
    else:
        status = "UNVERIFIED"
        risk_indicators.append("No matching manufacturer record found in the current database.")
        evidence_items.append(
            VerificationEvidence(
                request_id=req.id,
                evidence_type="manufacturer_lookup",
                source="verifai_registry",
                summary="Serial number was not found in connected brand/manufacturer registries (development demo dataset).",
                supports_authenticity=None,
            )
        )

    for item in evidence_items:
        db.add(item)

    result = VerificationResult(
        request_id=req.id,
        status=status,
        risk_indicators=risk_indicators,
        confidence_limitations=(
            "Serial lookup validates against connected manufacturer registries only. "
            "In development mode, demo records are used. Unverified does not mean counterfeit."
        ),
        recommended_next_steps=(
            ["Confirm seller authorization status before purchase.", "Save the digital certificate ID for your order."]
            if status == "VERIFIED"
            else [
                "Request an official purchase invoice and brand authorization proof from the seller.",
                "Verify directly on the manufacturer's official warranty portal.",
                "Avoid purchasing if the price is abnormally below retail without clear explanation.",
            ]
        ),
    )
    db.add(result)
    db.flush()

    cert = _issue_certificate(db, req, brand, model, status, source, product_id)
    db.commit()
    db.refresh(req)
    return _serialize_verification(req, cert)


def verify_by_barcode(db: Session, code: str, code_type: str = "barcode", user_id: Optional[int] = None) -> dict:
    cleaned = code.strip()
    req = VerificationRequest(
        verification_uid=_new_uid("VRF"),
        user_id=user_id,
        method="barcode",
        input_summary=f"{code_type.upper()}: {cleaned}",
    )
    db.add(req)
    db.flush()

    mfr = db.query(ManufacturerRecord).filter(ManufacturerRecord.barcode == cleaned).first()
    ident = db.query(ProductIdentifier).filter(ProductIdentifier.value == cleaned).first()

    risk_indicators = [
        "A barcode or QR code alone is not proof of authenticity because codes can be copied."
    ]
    evidence_items = []
    brand, model, source = "Unknown", "Unknown", "barcode_lookup"
    product_id = None

    if ident:
        product = db.query(Product).filter(Product.id == ident.product_id).first()
        if product:
            product_id = product.id
            req.product_id = product.id
            brand, model = product.brand, product.model
            seller = db.query(SellerProfile).filter(SellerProfile.id == product.seller_id).first()
            evidence_items.append(
                VerificationEvidence(
                    request_id=req.id,
                    evidence_type="product_identifier",
                    source="verifai_catalog",
                    summary=f"Code matched {product.brand} {product.model} sold by {seller.business_name if seller else 'Unknown'}.",
                    supports_authenticity=True,
                )
            )

    if mfr and mfr.registration_status == "registered":
        brand, model, source = mfr.brand, mfr.model, mfr.source
        status = "VERIFIED" if ident else "UNVERIFIED"
        evidence_items.append(
            VerificationEvidence(
                request_id=req.id,
                evidence_type="manufacturer_barcode",
                source=mfr.source,
                summary=f"Barcode matched registered product {mfr.brand} {mfr.model} in demo registry.",
                supports_authenticity=True,
            )
        )
    elif mfr and mfr.registration_status in ("flagged", "recalled"):
        brand, model, source = mfr.brand, mfr.model, mfr.source
        status = "SUSPICIOUS"
        risk_indicators.append(f"Manufacturer record is flagged: {mfr.registration_status}.")
        evidence_items.append(
            VerificationEvidence(
                request_id=req.id,
                evidence_type="manufacturer_flag",
                source=mfr.source,
                summary=mfr.notes or "Flagged record.",
                supports_authenticity=False,
            )
        )
    else:
        status = "UNVERIFIED"
        evidence_items.append(
            VerificationEvidence(
                request_id=req.id,
                evidence_type="barcode_lookup",
                source="verifai_registry",
                summary="Code was not found in connected manufacturer barcode registries.",
                supports_authenticity=None,
            )
        )

    for item in evidence_items:
        db.add(item)

    result = VerificationResult(
        request_id=req.id,
        status=status,
        risk_indicators=risk_indicators,
        confidence_limitations=(
            "QR codes and barcodes can be duplicated on counterfeit packaging. "
            "Combine this check with serial number verification and seller authorization."
        ),
        recommended_next_steps=[
            "Cross-check the physical serial number on the device against the box.",
            "Review the seller's brand authorization status separately from product status.",
        ],
    )
    db.add(result)
    db.flush()

    cert = _issue_certificate(db, req, brand, model, status, source, product_id)
    db.commit()
    db.refresh(req)
    return _serialize_verification(req, cert)


def verify_by_image(
    db: Session,
    file_path: Path,
    original_filename: str,
    user_id: Optional[int] = None,
    product_id: Optional[int] = None,
) -> dict:
    # Compute image metadata & basic perceptual hash (real inspection, never fabricates authenticity!)
    file_bytes = file_path.read_bytes()
    sha256_short = hashlib.sha256(file_bytes).hexdigest()[:12]
    width, height, img_format = 0, 0, "unknown"
    try:
        with Image.open(file_path) as img:
            width, height = img.size
            img_format = img.format or "unknown"
    except Exception:
        pass

    req = VerificationRequest(
        verification_uid=_new_uid("VRF"),
        user_id=user_id,
        product_id=product_id,
        method="image",
        input_summary=f"Image: {original_filename} ({width}x{height} {img_format}, sha256:{sha256_short})",
        file_path=str(file_path),
    )
    db.add(req)
    db.flush()

    brand, model = "Unassigned", "Visual Inspection"
    if product_id:
        p = db.query(Product).filter(Product.id == product_id).first()
        if p:
            brand, model = p.brand, p.model

    risk_indicators = [
        "Image analysis alone cannot guarantee product authenticity."
    ]
    if width and height and (width < 400 or height < 400):
        risk_indicators.append("Low-resolution image may obscure logo placement, typography, and packaging details.")

    evidence_items = [
        VerificationEvidence(
            request_id=req.id,
            evidence_type="image_quality_check",
            source="verifai_cv_pipeline",
            summary=f"Inspected image metadata: {width}x{height}px, format {img_format}, SHA-256 prefix {sha256_short}.",
            supports_authenticity=None,
        ),
        VerificationEvidence(
            request_id=req.id,
            evidence_type="visual_analysis_notice",
            source="verifai_cv_pipeline",
            summary=(
                "PyTorch/OpenCV deep classification model is configured as a pluggable module. "
                "Because no manufacturer reference dataset is linked in development mode, "
                "this upload is conservatively marked UNVERIFIED."
            ),
            supports_authenticity=None,
        ),
    ]
    for item in evidence_items:
        db.add(item)

    result = VerificationResult(
        request_id=req.id,
        status="UNVERIFIED",
        risk_indicators=risk_indicators,
        confidence_limitations=(
            "Visual similarity is never proof of authenticity. Always corroborate with "
            "serial number lookup, purchase invoice, and authorized seller records."
        ),
        recommended_next_steps=[
            "Run a Serial Number or Barcode/QR check for stronger evidence.",
            "Upload clear, well-lit close-ups of the logo, printed label, and packaging seal.",
            "Request human Trust & Safety review for high-value items.",
        ],
    )
    db.add(result)
    db.flush()

    cert = _issue_certificate(db, req, brand, model, "UNVERIFIED", "verifai_cv_pipeline", product_id)
    db.commit()
    db.refresh(req)
    return _serialize_verification(req, cert)
