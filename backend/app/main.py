import secrets
from pathlib import Path
from typing import Optional
from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import (
    AuditLog,
    CartItem,
    Complaint,
    CustomerProfile,
    Notification,
    Order,
    OrderItem,
    Payment,
    Product,
    ProductCategory,
    ProductCertificate,
    ProductIdentifier,
    ProductImage,
    Review,
    SellerDocument,
    SellerProfile,
    SellerTrustRecord,
    ShoppingCart,
    User,
    VerificationRequest,
    Wishlist,
)
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    hash_password,
    require_role,
    verify_password,
)
from app.services.assistant import answer_shopping_query
from app.services.verification import (
    _serialize_verification,
    verify_by_barcode,
    verify_by_image,
    verify_by_serial,
)

# Create tables on startup (use Alembic migrations for production PostgreSQL)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="AI Product Authentication, Multi-Vendor Marketplace & Trust Assistant API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Schemas ──────────────────────────────────────────────────────────────────

class RegisterIn(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=200)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="customer")
    business_name: Optional[str] = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class RefreshIn(BaseModel):
    refresh_token: str


class ProductIn(BaseModel):
    title: str
    brand: str
    model: str
    description: str
    price: float = Field(..., gt=0)
    stock: int = Field(default=10, ge=0)
    category_id: int
    specifications: dict = Field(default_factory=dict)
    image_url: Optional[str] = None


class SerialVerifyIn(BaseModel):
    serial_number: str = Field(..., min_length=3, max_length=128)


class BarcodeVerifyIn(BaseModel):
    code: str = Field(..., min_length=3, max_length=128)
    code_type: str = Field(default="barcode")


class CartAddIn(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=20)


class OrderCreateIn(BaseModel):
    shipping_address: str = Field(..., min_length=5)
    payment_method: str = Field(default="upi_sandbox")


class AssistantIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field(default="en")


class SellerRegisterIn(BaseModel):
    business_name: str
    business_reg_no: Optional[str] = None
    gst_number: Optional[str] = None
    description: Optional[str] = None


class SellerApprovalIn(BaseModel):
    approval_status: str  # approved | rejected | suspended


# ─── Helpers ──────────────────────────────────────────────────────────────────

def serialize_product(db: Session, p: Product) -> dict:
    seller = db.query(SellerProfile).filter(SellerProfile.id == p.seller_id).first()
    category = db.query(ProductCategory).filter(ProductCategory.id == p.category_id).first()
    trust_records = (
        db.query(SellerTrustRecord).filter(SellerTrustRecord.seller_id == seller.id).all()
        if seller
        else []
    )
    return {
        "id": p.id,
        "title": p.title,
        "brand": p.brand,
        "model": p.model,
        "description": p.description,
        "price": p.price,
        "currency": p.currency,
        "stock": p.stock,
        "specifications": p.specifications or {},
        "verification_status": p.verification_status,
        "trust_summary": p.trust_summary,
        "is_demo": p.is_demo,
        "category": {"id": category.id, "name": category.name, "slug": category.slug} if category else None,
        "images": [{"id": img.id, "url": img.url, "is_primary": img.is_primary} for img in p.images],
        "product_trust": {
            "status": p.verification_status,
            "has_identifiers": len(p.identifiers) > 0,
            "identifier_types": list({i.id_type for i in p.identifiers}),
            "evidence_note": p.trust_summary or "No manufacturer record linked yet.",
        },
        "seller_trust": {
            "seller_id": seller.id if seller else None,
            "business_name": seller.business_name if seller else "Unknown",
            "approval_status": seller.approval_status if seller else "pending",
            "identity_verified": seller.identity_verified if seller else False,
            "brand_authorized": seller.brand_authorized if seller else False,
            "indicators": [
                {"indicator": r.indicator, "status": r.status, "details": r.details}
                for r in trust_records
            ],
        },
        "created_at": p.created_at.isoformat(),
    }


def log_audit(db: Session, actor_id: Optional[int], action: str, entity_type: str, entity_id: str, details: dict = None):
    db.add(AuditLog(
        actor_user_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details or {},
    ))


# ─── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "demo_mode": settings.DEMO_MODE,
    }


# ─── Authentication APIs ──────────────────────────────────────────────────────

@app.post("/api/auth/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email.lower()).first():
        raise HTTPException(status_code=409, detail="Email is already registered")
    role = body.role if body.role in ("customer", "seller") else "customer"
    user = User(
        email=body.email.lower(),
        full_name=body.full_name,
        password_hash=hash_password(body.password),
        role=role,
    )
    db.add(user)
    db.flush()
    db.add(CustomerProfile(user_id=user.id))
    if role == "seller":
        db.add(SellerProfile(
            user_id=user.id,
            business_name=body.business_name or f"{body.full_name}'s Store",
            approval_status="pending",
        ))
    log_audit(db, user.id, "user_registered", "user", user.id, {"role": role})
    db.commit()
    access = create_access_token({"sub": str(user.id), "role": user.role})
    refresh = create_refresh_token({"sub": str(user.id), "role": user.role})
    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role},
    }


@app.post("/api/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    access = create_access_token({"sub": str(user.id), "role": user.role})
    refresh = create_refresh_token({"sub": str(user.id), "role": user.role})
    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role},
    }


@app.post("/api/auth/refresh")
def refresh_token(body: RefreshIn, db: Session = Depends(get_db)):
    payload = decode_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {
        "access_token": create_access_token({"sub": str(user.id), "role": user.role}),
        "refresh_token": create_refresh_token({"sub": str(user.id), "role": user.role}),
        "token_type": "bearer",
    }


@app.post("/api/auth/logout")
def logout():
    return {"message": "Logged out successfully. Discard tokens client-side."}


@app.get("/api/auth/me")
def get_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role}


# ─── Categories & Products APIs ───────────────────────────────────────────────

@app.get("/api/categories")
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(ProductCategory).all()
    return [{"id": c.id, "name": c.name, "slug": c.slug, "description": c.description, "icon": c.icon} for c in cats]


@app.get("/api/products")
def list_products(
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = db.query(Product).filter(Product.is_deleted == False)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Product.title.ilike(like)) | (Product.brand.ilike(like)) | (Product.model.ilike(like))
        )
    if category:
        cat = db.query(ProductCategory).filter(ProductCategory.slug == category).first()
        if cat:
            query = query.filter(Product.category_id == cat.id)
    if status_filter and status_filter.upper() in ("VERIFIED", "SUSPICIOUS", "UNVERIFIED"):
        query = query.filter(Product.verification_status == status_filter.upper())
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": [serialize_product(db, p) for p in items],
    }


@app.get("/api/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == product_id, Product.is_deleted == False).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product(db, p)


@app.post("/api/products", status_code=201)
def create_product(
    body: ProductIn,
    user: User = Depends(require_role("seller", "admin")),
    db: Session = Depends(get_db),
):
    seller = db.query(SellerProfile).filter(SellerProfile.user_id == user.id).first()
    if not seller:
        seller = db.query(SellerProfile).first()
    if not seller:
        raise HTTPException(status_code=400, detail="Seller profile required")
    # Never automatically label seller-uploaded products as genuine!
    p = Product(
        seller_id=seller.id,
        category_id=body.category_id,
        title=body.title,
        brand=body.brand,
        model=body.model,
        description=body.description,
        price=body.price,
        stock=body.stock,
        specifications=body.specifications,
        verification_status="UNVERIFIED",
        trust_summary="Awaiting authenticity evidence and verification review.",
        is_demo=settings.DEMO_MODE,
    )
    db.add(p)
    db.flush()
    if body.image_url:
        db.add(ProductImage(product_id=p.id, url=body.image_url, is_primary=True))
    log_audit(db, user.id, "product_created", "product", p.id, {"title": p.title})
    db.commit()
    db.refresh(p)
    return serialize_product(db, p)


@app.put("/api/products/{product_id}")
def update_product(
    product_id: int,
    body: ProductIn,
    user: User = Depends(require_role("seller", "admin")),
    db: Session = Depends(get_db),
):
    p = db.query(Product).filter(Product.id == product_id, Product.is_deleted == False).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    p.title = body.title
    p.brand = body.brand
    p.model = body.model
    p.description = body.description
    p.price = body.price
    p.stock = body.stock
    p.category_id = body.category_id
    p.specifications = body.specifications
    db.commit()
    db.refresh(p)
    return serialize_product(db, p)


@app.delete("/api/products/{product_id}")
def delete_product(
    product_id: int,
    user: User = Depends(require_role("seller", "admin")),
    db: Session = Depends(get_db),
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    p.is_deleted = True
    log_audit(db, user.id, "product_deleted", "product", p.id)
    db.commit()
    return {"message": "Product soft-deleted"}


# ─── Verification APIs ────────────────────────────────────────────────────────

@app.post("/api/verify/serial")
def api_verify_serial(body: SerialVerifyIn, db: Session = Depends(get_db)):
    return verify_by_serial(db, body.serial_number)


@app.post("/api/verify/barcode")
def api_verify_barcode(body: BarcodeVerifyIn, db: Session = Depends(get_db)):
    return verify_by_barcode(db, body.code, body.code_type)


@app.post("/api/verify/image")
async def api_verify_image(
    file: UploadFile = File(...),
    product_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are supported.")
    data = await file.read()
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit.")
    safe_name = f"{secrets.token_hex(8)}_{Path(file.filename or 'upload.png').name}"
    dest = Path(settings.UPLOAD_DIR) / safe_name
    dest.write_bytes(data)
    return verify_by_image(db, dest, file.filename or "upload.png", product_id=product_id)


@app.get("/api/verify/history")
def api_verify_history(limit: int = Query(20, ge=1, le=50), db: Session = Depends(get_db)):
    reqs = db.query(VerificationRequest).order_by(VerificationRequest.created_at.desc()).limit(limit).all()
    items = []
    for r in reqs:
        cert = db.query(ProductCertificate).filter(ProductCertificate.verification_request_id == r.id).first()
        items.append(_serialize_verification(r, cert))
    return {"items": items}


@app.get("/api/verify/{verification_id}")
def api_verify_get(verification_id: str, db: Session = Depends(get_db)):
    req = db.query(VerificationRequest).filter(VerificationRequest.verification_uid == verification_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Verification record not found")
    cert = db.query(ProductCertificate).filter(ProductCertificate.verification_request_id == req.id).first()
    return _serialize_verification(req, cert)


# ─── Cart & Orders APIs ───────────────────────────────────────────────────────

@app.get("/api/cart")
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(ShoppingCart).filter(ShoppingCart.user_id == user.id).first()
    if not cart:
        return {"items": [], "subtotal": 0.0, "currency": "INR"}
    items = []
    subtotal = 0.0
    for ci in cart.items:
        p = db.query(Product).filter(Product.id == ci.product_id).first()
        if not p:
            continue
        line_total = p.price * ci.quantity
        subtotal += line_total
        items.append({
            "id": ci.id,
            "product_id": p.id,
            "title": p.title,
            "brand": p.brand,
            "price": p.price,
            "quantity": ci.quantity,
            "line_total": line_total,
            "verification_status": p.verification_status,
            "image": p.images[0].url if p.images else None,
        })
    return {"items": items, "subtotal": subtotal, "currency": "INR"}


@app.post("/api/cart")
def add_to_cart(body: CartAddIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == body.product_id, Product.is_deleted == False).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    cart = db.query(ShoppingCart).filter(ShoppingCart.user_id == user.id).first()
    if not cart:
        cart = ShoppingCart(user_id=user.id)
        db.add(cart)
        db.flush()
    existing = db.query(CartItem).filter(CartItem.cart_id == cart.id, CartItem.product_id == body.product_id).first()
    if existing:
        existing.quantity += body.quantity
    else:
        db.add(CartItem(cart_id=cart.id, product_id=body.product_id, quantity=body.quantity))
    db.commit()
    return get_cart(user, db)


@app.delete("/api/cart/{item_id}")
def remove_from_cart(item_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(ShoppingCart).filter(ShoppingCart.user_id == user.id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return get_cart(user, db)


@app.post("/api/orders", status_code=201)
def create_order(body: OrderCreateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(ShoppingCart).filter(ShoppingCart.user_id == user.id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    total = 0.0
    order = Order(
        order_number=f"VRF-ORD-{secrets.token_hex(4).upper()}",
        user_id=user.id,
        total_amount=0.0,
        status="confirmed_sandbox",
        shipping_address=body.shipping_address,
    )
    db.add(order)
    db.flush()
    for ci in cart.items:
        p = db.query(Product).filter(Product.id == ci.product_id).first()
        if not p:
            continue
        total += p.price * ci.quantity
        db.add(OrderItem(
            order_id=order.id,
            product_id=p.id,
            seller_id=p.seller_id,
            title=p.title,
            unit_price=p.price,
            quantity=ci.quantity,
        ))
    order.total_amount = total
    db.add(Payment(
        order_id=order.id,
        provider=settings.PAYMENT_PROVIDER,
        provider_payment_id=f"pay_sandbox_{secrets.token_hex(5)}",
        amount=total,
        method=body.payment_method,
        status="captured",
        is_sandbox=True,
    ))
    db.add(Notification(
        user_id=user.id,
        title="Order Placed (Sandbox)",
        message=f"Order {order.order_number} confirmed in development sandbox mode.",
        category="order",
    ))
    for ci in list(cart.items):
        db.delete(ci)
    db.commit()
    db.refresh(order)
    return {
        "id": order.id,
        "order_number": order.order_number,
        "total_amount": order.total_amount,
        "currency": order.currency,
        "status": order.status,
        "sandbox_notice": "No real payment was charged. Connect Razorpay/Stripe credentials for production.",
    }


@app.get("/api/orders")
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.created_at.desc()).all()
    return {
        "items": [
            {
                "id": o.id,
                "order_number": o.order_number,
                "total_amount": o.total_amount,
                "currency": o.currency,
                "status": o.status,
                "shipping_address": o.shipping_address,
                "created_at": o.created_at.isoformat(),
                "items": [
                    {"title": i.title, "unit_price": i.unit_price, "quantity": i.quantity}
                    for i in o.items
                ],
            }
            for o in orders
        ]
    }


@app.get("/api/orders/{order_id}")
def get_order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    o = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "id": o.id,
        "order_number": o.order_number,
        "total_amount": o.total_amount,
        "status": o.status,
        "shipping_address": o.shipping_address,
        "items": [{"title": i.title, "unit_price": i.unit_price, "quantity": i.quantity} for i in o.items],
    }


# ─── AI Shopping Assistant ────────────────────────────────────────────────────

@app.post("/api/assistant/chat")
def assistant_chat(body: AssistantIn, db: Session = Depends(get_db)):
    return answer_shopping_query(db, body.message, body.language)


# ─── Seller Portal APIs ───────────────────────────────────────────────────────

@app.post("/api/seller/register")
def seller_register(body: SellerRegisterIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(SellerProfile).filter(SellerProfile.user_id == user.id).first()
    if existing:
        raise HTTPException(status_code=409, detail="Seller profile already exists")
    s = SellerProfile(
        user_id=user.id,
        business_name=body.business_name,
        business_reg_no=body.business_reg_no,
        gst_number=body.gst_number,
        description=body.description,
        approval_status="pending",
    )
    user.role = "seller"
    db.add(s)
    db.commit()
    return {"message": "Seller application submitted for admin review", "approval_status": "pending"}


@app.get("/api/seller/dashboard")
def seller_dashboard(user: User = Depends(require_role("seller", "admin")), db: Session = Depends(get_db)):
    seller = db.query(SellerProfile).filter(SellerProfile.user_id == user.id).first()
    if not seller:
        seller = db.query(SellerProfile).first()
    products = db.query(Product).filter(Product.seller_id == seller.id, Product.is_deleted == False).all() if seller else []
    order_items = db.query(OrderItem).filter(OrderItem.seller_id == seller.id).all() if seller else []
    revenue = sum(i.unit_price * i.quantity for i in order_items)
    return {
        "seller": {
            "business_name": seller.business_name if seller else "Demo Seller",
            "approval_status": seller.approval_status if seller else "pending",
            "identity_verified": seller.identity_verified if seller else False,
            "brand_authorized": seller.brand_authorized if seller else False,
        },
        "stats": {
            "total_listings": len(products),
            "verified_listings": sum(1 for p in products if p.verification_status == "VERIFIED"),
            "orders_count": len(order_items),
            "revenue_inr": revenue,
        },
    }


@app.get("/api/seller/products")
def seller_products(user: User = Depends(require_role("seller", "admin")), db: Session = Depends(get_db)):
    seller = db.query(SellerProfile).filter(SellerProfile.user_id == user.id).first()
    if not seller:
        seller = db.query(SellerProfile).first()
    products = db.query(Product).filter(Product.seller_id == seller.id, Product.is_deleted == False).all() if seller else []
    return {"items": [serialize_product(db, p) for p in products]}


@app.get("/api/seller/orders")
def seller_orders(user: User = Depends(require_role("seller", "admin")), db: Session = Depends(get_db)):
    seller = db.query(SellerProfile).filter(SellerProfile.user_id == user.id).first()
    if not seller:
        seller = db.query(SellerProfile).first()
    order_items = db.query(OrderItem).filter(OrderItem.seller_id == seller.id).all() if seller else []
    return {
        "items": [
            {"order_id": i.order_id, "title": i.title, "unit_price": i.unit_price, "quantity": i.quantity}
            for i in order_items
        ]
    }


# ─── Admin Control Center APIs ────────────────────────────────────────────────

@app.get("/api/admin/dashboard")
def admin_dashboard(db: Session = Depends(get_db)):
    return {
        "analytics": {
            "total_customers": db.query(User).filter(User.role == "customer").count(),
            "active_sellers": db.query(SellerProfile).filter(SellerProfile.approval_status == "approved").count(),
            "pending_sellers": db.query(SellerProfile).filter(SellerProfile.approval_status == "pending").count(),
            "total_listings": db.query(Product).filter(Product.is_deleted == False).count(),
            "verification_requests": db.query(VerificationRequest).count(),
            "total_orders": db.query(Order).count(),
        },
        "demo_mode": settings.DEMO_MODE,
    }


@app.get("/api/admin/sellers")
def admin_sellers(db: Session = Depends(get_db)):
    sellers = db.query(SellerProfile).all()
    return {
        "items": [
            {
                "id": s.id,
                "business_name": s.business_name,
                "gst_number": s.gst_number,
                "approval_status": s.approval_status,
                "identity_verified": s.identity_verified,
                "brand_authorized": s.brand_authorized,
            }
            for s in sellers
        ]
    }


@app.patch("/api/admin/sellers/{seller_id}")
def admin_update_seller(seller_id: int, body: SellerApprovalIn, db: Session = Depends(get_db)):
    s = db.query(SellerProfile).filter(SellerProfile.id == seller_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Seller not found")
    if body.approval_status not in ("approved", "rejected", "suspended", "pending"):
        raise HTTPException(status_code=400, detail="Invalid status")
    s.approval_status = body.approval_status
    if body.approval_status == "approved":
        s.identity_verified = True
    log_audit(db, None, "seller_status_updated", "seller", s.id, {"status": body.approval_status})
    db.commit()
    return {"id": s.id, "approval_status": s.approval_status}


@app.get("/api/admin/verifications")
def admin_verifications(db: Session = Depends(get_db)):
    return api_verify_history(limit=30, db=db)


@app.get("/api/admin/reports")
def admin_reports(db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(25).all()
    return {
        "audit_logs": [
            {"id": l.id, "action": l.action, "entity_type": l.entity_type, "entity_id": l.entity_id, "created_at": l.created_at.isoformat()}
            for l in logs
        ]
    }


# ─── Wishlist, Reviews, Notifications & Certificates APIs ─────────────────────

class WishlistIn(BaseModel):
    product_id: int


class ReviewIn(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)


@app.get("/api/wishlist")
def get_wishlist(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Wishlist).filter(Wishlist.user_id == user.id).all()
    items = []
    for r in rows:
        p = db.query(Product).filter(Product.id == r.product_id, Product.is_deleted == False).first()
        if p:
            items.append(serialize_product(db, p))
    return {"items": items}


@app.post("/api/wishlist", status_code=201)
def add_wishlist(body: WishlistIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.query(Product).filter(Product.id == body.product_id, Product.is_deleted == False).first():
        raise HTTPException(status_code=404, detail="Product not found")
    existing = db.query(Wishlist).filter(Wishlist.user_id == user.id, Wishlist.product_id == body.product_id).first()
    if not existing:
        db.add(Wishlist(user_id=user.id, product_id=body.product_id))
        db.commit()
    return {"message": "Added to wishlist"}


@app.delete("/api/wishlist/{product_id}")
def remove_wishlist(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(Wishlist).filter(Wishlist.user_id == user.id, Wishlist.product_id == product_id).first()
    if row:
        db.delete(row)
        db.commit()
    return {"message": "Removed from wishlist"}


@app.get("/api/products/{product_id}/reviews")
def list_reviews(product_id: int, db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(Review.product_id == product_id).order_by(Review.created_at.desc()).all()
    return {
        "items": [
            {
                "id": r.id,
                "rating": r.rating,
                "comment": r.comment,
                "created_at": r.created_at.isoformat(),
            }
            for r in reviews
        ]
    }


@app.post("/api/products/{product_id}/reviews", status_code=201)
def add_review(product_id: int, body: ReviewIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.query(Product).filter(Product.id == product_id, Product.is_deleted == False).first():
        raise HTTPException(status_code=404, detail="Product not found")
    r = Review(product_id=product_id, user_id=user.id, rating=body.rating, comment=body.comment)
    db.add(r)
    db.commit()
    return {"id": r.id, "rating": r.rating, "comment": r.comment}


@app.get("/api/notifications")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    notes = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).all()
    return {
        "items": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "category": n.category,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notes
        ]
    }


@app.patch("/api/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notif_id, Notification.user_id == user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"id": n.id, "is_read": True}


@app.get("/api/certificates/{certificate_uid}")
def get_certificate(certificate_uid: str, db: Session = Depends(get_db)):
    cert = db.query(ProductCertificate).filter(ProductCertificate.certificate_uid == certificate_uid).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return {
        "certificate_uid": cert.certificate_uid,
        "brand": cert.brand,
        "model": cert.model,
        "status": cert.status,
        "source": cert.source,
        "signature": cert.signature,
        "issued_at": cert.issued_at.isoformat(),
        "disclaimer": "Certificates do not imply manufacturer approval unless genuine authorization exists.",
    }

