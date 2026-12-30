from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, Text, JSON, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


# 1. users
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), default="customer", nullable=False, index=True)  # customer | seller | admin
    is_active = Column(Boolean, default=True, nullable=False)
    mfa_enabled = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    customer_profile = relationship("CustomerProfile", back_populates="user", uselist=False)
    seller_profile = relationship("SellerProfile", back_populates="user", uselist=False)
    admin_profile = relationship("AdministratorProfile", back_populates="user", uselist=False)


# 2. customer_profiles
class CustomerProfile(Base):
    __tablename__ = "customer_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    phone = Column(String(32), nullable=True)
    default_address = Column(Text, nullable=True)
    preferred_language = Column(String(16), default="en", nullable=False)  # en | ta
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    user = relationship("User", back_populates="customer_profile")


# 3. seller_profiles
class SellerProfile(Base):
    __tablename__ = "seller_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    business_name = Column(String(200), nullable=False)
    business_reg_no = Column(String(100), nullable=True)
    gst_number = Column(String(64), nullable=True)
    approval_status = Column(String(32), default="pending", nullable=False, index=True)  # pending | approved | rejected | suspended
    identity_verified = Column(Boolean, default=False, nullable=False)
    brand_authorized = Column(Boolean, default=False, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="seller_profile")
    products = relationship("Product", back_populates="seller")
    documents = relationship("SellerDocument", back_populates="seller")
    trust_records = relationship("SellerTrustRecord", back_populates="seller")


# 4. administrator_profiles
class AdministratorProfile(Base):
    __tablename__ = "administrator_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    department = Column(String(120), default="Trust & Safety", nullable=False)
    permissions = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    user = relationship("User", back_populates="admin_profile")


# 6. product_categories
class ProductCategory(Base):
    __tablename__ = "product_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(64), nullable=True)
    products = relationship("Product", back_populates="category")


# 5. products
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("product_categories.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False, index=True)
    brand = Column(String(120), nullable=False, index=True)
    model = Column(String(120), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    specifications = Column(JSON, default=dict)
    verification_status = Column(String(32), default="UNVERIFIED", nullable=False, index=True)  # VERIFIED | SUSPICIOUS | UNVERIFIED
    trust_summary = Column(Text, nullable=True)
    is_demo = Column(Boolean, default=True, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    seller = relationship("SellerProfile", back_populates="products")
    category = relationship("ProductCategory", back_populates="products")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    identifiers = relationship("ProductIdentifier", back_populates="product", cascade="all, delete-orphan")


# 7. product_images
class ProductImage(Base):
    __tablename__ = "product_images"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    url = Column(String(512), nullable=False)
    alt_text = Column(String(255), nullable=True)
    is_primary = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    product = relationship("Product", back_populates="images")


# 8. product_identifiers
class ProductIdentifier(Base):
    __tablename__ = "product_identifiers"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    id_type = Column(String(32), nullable=False)  # barcode | qr | serial | imei
    value = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("id_type", "value", name="uq_identifier_type_value"),)
    product = relationship("Product", back_populates="identifiers")


# 9. manufacturer_records
class ManufacturerRecord(Base):
    __tablename__ = "manufacturer_records"
    id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(120), nullable=False, index=True)
    model = Column(String(120), nullable=False)
    serial_number = Column(String(255), unique=True, index=True, nullable=True)
    barcode = Column(String(255), index=True, nullable=True)
    registration_status = Column(String(64), default="registered", nullable=False)  # registered | recalled | flagged | unknown
    authorized_seller = Column(String(200), nullable=True)
    source = Column(String(120), default="demo_registry", nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 10. verification_requests
class VerificationRequest(Base):
    __tablename__ = "verification_requests"
    id = Column(Integer, primary_key=True, index=True)
    verification_uid = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True, index=True)
    method = Column(String(32), nullable=False)  # image | barcode | serial
    input_summary = Column(String(512), nullable=False)
    file_path = Column(String(512), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    result = relationship("VerificationResult", back_populates="request", uselist=False)
    evidence = relationship("VerificationEvidence", back_populates="request", cascade="all, delete-orphan")


# 11. verification_results
class VerificationResult(Base):
    __tablename__ = "verification_results"
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("verification_requests.id"), unique=True, nullable=False)
    status = Column(String(32), nullable=False, index=True)  # VERIFIED | SUSPICIOUS | UNVERIFIED
    risk_indicators = Column(JSON, default=list)
    confidence_limitations = Column(Text, nullable=False)
    recommended_next_steps = Column(JSON, default=list)
    verified_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    reviewed_by_admin_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    request = relationship("VerificationRequest", back_populates="result")


# 12. verification_evidence
class VerificationEvidence(Base):
    __tablename__ = "verification_evidence"
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("verification_requests.id"), nullable=False, index=True)
    evidence_type = Column(String(64), nullable=False)
    source = Column(String(120), nullable=False)
    summary = Column(Text, nullable=False)
    supports_authenticity = Column(Boolean, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    request = relationship("VerificationRequest", back_populates="evidence")


# 13. seller_documents
class SellerDocument(Base):
    __tablename__ = "seller_documents"
    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False, index=True)
    doc_type = Column(String(64), nullable=False)  # business_license | gst | brand_authorization | invoice
    file_name = Column(String(255), nullable=False)
    status = Column(String(32), default="pending", nullable=False)  # pending | approved | rejected
    uploaded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    seller = relationship("SellerProfile", back_populates="documents")


# 14. seller_trust_records
class SellerTrustRecord(Base):
    __tablename__ = "seller_trust_records"
    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False, index=True)
    indicator = Column(String(120), nullable=False)
    status = Column(String(32), nullable=False)  # verified | warning | pending
    details = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    seller = relationship("SellerProfile", back_populates="trust_records")


# 15. shopping_carts
class ShoppingCart(Base):
    __tablename__ = "shopping_carts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")


# 16. cart_items
class CartItem(Base):
    __tablename__ = "cart_items"
    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(Integer, ForeignKey("shopping_carts.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    cart = relationship("ShoppingCart", back_populates="items")
    product = relationship("Product")


# 17. wishlists
class Wishlist(Base):
    __tablename__ = "wishlists"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("user_id", "product_id", name="uq_wishlist_user_product"),)


# 18. orders
class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    total_amount = Column(Float, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(String(32), default="pending_payment", nullable=False, index=True)
    shipping_address = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


# 19. order_items
class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False)
    title = Column(String(255), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    order = relationship("Order", back_populates="items")


# 20. payments
class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    provider = Column(String(64), default="razorpay_sandbox", nullable=False)
    provider_payment_id = Column(String(128), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    method = Column(String(64), default="upi_sandbox", nullable=False)
    status = Column(String(32), default="initiated", nullable=False)  # initiated | captured | failed | refunded
    is_sandbox = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 21. refunds
class Refund(Base):
    __tablename__ = "refunds"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=True)
    amount = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(32), default="requested", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 22. shipments
class Shipment(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    carrier = Column(String(100), default="VERIFAI Express (Demo)", nullable=False)
    tracking_number = Column(String(120), unique=True, nullable=False)
    status = Column(String(32), default="processing", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 23. reviews
class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 24. complaints
class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=True)
    subject = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(32), default="open", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 25. notifications
class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(64), default="general", nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 26. audit_logs
class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    actor_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(120), nullable=False, index=True)
    entity_type = Column(String(80), nullable=False)
    entity_id = Column(String(80), nullable=True)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 27. product_certificates
class ProductCertificate(Base):
    __tablename__ = "product_certificates"
    id = Column(Integer, primary_key=True, index=True)
    certificate_uid = Column(String(64), unique=True, index=True, nullable=False)
    verification_request_id = Column(Integer, ForeignKey("verification_requests.id"), unique=True, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    brand = Column(String(120), nullable=False)
    model = Column(String(120), nullable=False)
    status = Column(String(32), nullable=False)
    source = Column(String(120), nullable=False)
    signature = Column(String(128), nullable=False)
    issued_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


Index("ix_products_brand_status", Product.brand, Product.verification_status)
