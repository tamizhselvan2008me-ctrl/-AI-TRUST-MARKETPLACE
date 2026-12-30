from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models import Product, SellerProfile


def answer_shopping_query(db: Session, message: str, language: str = "en") -> dict:
    """
    VERIFAI AI Assistant grounded strictly in live marketplace database records.
    Supports English ('en') and Tamil ('ta').
    Never fabricates verification evidence or guarantees authenticity.
    """
    q = message.strip().lower()
    is_ta = language == "ta"

    # Find matching products from live DB
    terms = [t for t in q.replace("?", "").replace(",", "").split() if len(t) > 2]
    query = db.query(Product).filter(Product.is_deleted == False)
    if terms:
        filters = []
        for t in terms[:4]:
            filters.extend([
                Product.title.ilike(f"%{t}%"),
                Product.brand.ilike(f"%{t}%"),
                Product.model.ilike(f"%{t}%"),
                Product.description.ilike(f"%{t}%"),
            ])
        matched = query.filter(or_(*filters)).limit(4).all()
    else:
        matched = query.limit(4).all()

    if not matched:
        matched = db.query(Product).filter(Product.is_deleted == False).limit(3).all()

    product_cards = []
    for p in matched:
        seller = db.query(SellerProfile).filter(SellerProfile.id == p.seller_id).first()
        product_cards.append({
            "id": p.id,
            "title": p.title,
            "brand": p.brand,
            "price": p.price,
            "currency": p.currency,
            "verification_status": p.verification_status,
            "seller_name": seller.business_name if seller else "Unknown",
            "seller_approved": seller.approval_status == "approved" if seller else False,
        })

    if "verify" in q or "authentic" in q or "fake" in q or "சரிபார்" in q or "நம்பக" in q:
        if is_ta:
            reply = (
                "VERIFAI தயாரிப்பு நம்பகத்தன்மையைத் தனித்தனியாக மதிப்பிடுகிறது: "
                "1) தயாரிப்பு நம்பகத்தன்மை (சீரியல் எண், உற்பத்தியாளர் பதிவுகள், ஆதாரங்கள்), "
                "2) விற்பனையாளர் நம்பகத்தன்மை (அடையாளச் சரிபார்ப்பு, பிராண்ட் அனுமதி). "
                "படப் பகுப்பாய்வு மட்டுமே 100% நம்பகத்தன்மைக்கு உத்தரவாதம் அளிக்காது."
            )
        else:
            reply = (
                "VERIFAI evaluates **Product Trust** (manufacturer records, serial validation, evidence) "
                "separately from **Seller Trust** (identity verification, brand authorization, compliance). "
                "Please note: AI image analysis alone never guarantees authenticity. Use the Verification Scanner "
                "with a serial number or invoice for stronger evidence."
            )
    elif "compare" in q or "ஒப்பிடு" in q:
        names = ", ".join(p["title"] for p in product_cards[:3])
        if is_ta:
            reply = (
                f"எங்கள் தரவுத்தளத்தில் உள்ள தயாரிப்புகளை ஒப்பிடலாம்: {names}. "
                "ஒவ்வொரு தயாரிப்பின் விலை, விற்பனையாளர் அனுமதி மற்றும் சரிபார்ப்பு நிலையை கீழே பாருங்கள்."
            )
        else:
            reply = (
                f"Here are matching products from our live catalog you can compare: {names}. "
                "Always review both the product's verification status and the seller's authorization separately."
            )
    else:
        if is_ta:
            reply = (
                f"உங்கள் கேள்விக்கு ஏற்ற {len(product_cards)} தயாரிப்புகளை VERIFAI சந்தையில் கண்டறிந்தேன். "
                "வாங்கும் முன் தயாரிப்பின் சரிபார்ப்புச் சான்றிதழையும் விற்பனையாளர் விவரங்களையும் சரிபார்க்கவும்."
            )
        else:
            reply = (
                f"I found {len(product_cards)} relevant item(s) in the live VERIFAI catalog. "
                "Note: sample catalog items are clearly labeled as demo data in development mode. "
                "Ask me to explain verification statuses, compare prices, or check seller details."
            )

    return {
        "reply": reply,
        "language": language,
        "grounded_in_catalog": True,
        "products": product_cards,
        "disclaimer": (
            "தரவுத்தளத் தகவல்களை அடிப்படையாகக் கொண்டது."
            if is_ta
            else "Responses use live VERIFAI catalog data and do not fabricate authenticity claims."
        ),
    }
