"""Seed script populating clearly labeled DEVELOPMENT DEMO data for VERIFAI."""
from app.database import Base, SessionLocal, engine
from app.models import (
    AdministratorProfile,
    CustomerProfile,
    ManufacturerRecord,
    Product,
    ProductCategory,
    ProductIdentifier,
    ProductImage,
    SellerProfile,
    SellerTrustRecord,
    User,
)
from app.security import hash_password

Base.metadata.create_all(bind=engine)


def run_seed():
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == "admin@verifai.demo").first():
            print("Database already seeded.")
            return

        # Users (demo credentials clearly documented in README)
        admin = User(
            email="admin@verifai.demo",
            full_name="VERIFAI Admin",
            password_hash=hash_password("Admin@123"),
            role="admin",
        )
        seller1_user = User(
            email="seller@verifai.demo",
            full_name="Aarav Electronics",
            password_hash=hash_password("Seller@123"),
            role="seller",
        )
        seller2_user = User(
            email="pending@verifai.demo",
            full_name="Metro Gadgets",
            password_hash=hash_password("Seller@123"),
            role="seller",
        )
        customer = User(
            email="customer@verifai.demo",
            full_name="Priya Sharma",
            password_hash=hash_password("Customer@123"),
            role="customer",
        )
        db.add_all([admin, seller1_user, seller2_user, customer])
        db.flush()

        db.add(AdministratorProfile(user_id=admin.id, department="Trust & Safety"))
        db.add(CustomerProfile(user_id=customer.id, preferred_language="en", default_address="Chennai, Tamil Nadu, India"))

        s1 = SellerProfile(
            user_id=seller1_user.id,
            business_name="Aarav Authorized Retail (Demo)",
            gst_number="33AABCA1234F1Z5",
            approval_status="approved",
            identity_verified=True,
            brand_authorized=True,
            description="Demo approved electronics and accessories partner.",
        )
        s2 = SellerProfile(
            user_id=seller2_user.id,
            business_name="Metro Gadgets (Pending Demo)",
            gst_number="29AABCM5678G1Z2",
            approval_status="pending",
            identity_verified=False,
            brand_authorized=False,
            description="Demo seller awaiting admin approval.",
        )
        db.add_all([s1, s2])
        db.flush()

        db.add_all([
            SellerTrustRecord(seller_id=s1.id, indicator="Identity Verification", status="verified", details="Demo KYC verified"),
            SellerTrustRecord(seller_id=s1.id, indicator="Brand Authorization", status="verified", details="Demo authorization letter on file"),
            SellerTrustRecord(seller_id=s2.id, indicator="Identity Verification", status="pending", details="Awaiting document review"),
        ])

        # Categories
        cats = [
            ProductCategory(name="Electronics", slug="electronics", description="Audio, wearables & smart gear", icon="cpu"),
            ProductCategory(name="Smartphones", slug="smartphones", description="Verified smartphones & tablets", icon="smartphone"),
            ProductCategory(name="Computers", slug="computers", description="Laptops & accessories", icon="laptop"),
            ProductCategory(name="Watches", slug="watches", description="Luxury & smart watches", icon="watch"),
            ProductCategory(name="Shoes", slug="shoes", description="Authentic footwear", icon="footprints"),
            ProductCategory(name="Fashion", slug="fashion", description="Verified apparel & bags", icon="shopping-bag"),
        ]
        db.add_all(cats)
        db.flush()
        cat_map = {c.slug: c.id for c in cats}

        # Demo products
        demo_products = [
            {
                "seller_id": s1.id,
                "category_id": cat_map["electronics"],
                "title": "Sony WH-1000XM5 Wireless Headphones",
                "brand": "Sony",
                "model": "WH-1000XM5",
                "description": "Industry-leading noise cancelling headphones with 30-hour battery life. (Demo listing)",
                "price": 26990.0,
                "stock": 14,
                "verification_status": "VERIFIED",
                "trust_summary": "Demo manufacturer serial and authorized seller record matched.",
                "serial": "SNY-XM5-2026-001",
                "barcode": "4548736132566",
                "image": "/images/image_1.png",
                "specs": {"Driver": "30mm", "Battery": "30 hours", "ANC": "Dual Processor V1"},
            },
            {
                "seller_id": s1.id,
                "category_id": cat_map["smartphones"],
                "title": "Apple iPhone 15 Pro (128GB)",
                "brand": "Apple",
                "model": "A2848",
                "description": "Titanium design, A17 Pro chip, and pro camera system. (Demo listing)",
                "price": 119900.0,
                "stock": 8,
                "verification_status": "VERIFIED",
                "trust_summary": "Demo manufacturer record matched in VERIFAI registry.",
                "serial": "APL-15P-2026-884",
                "barcode": "0194253939821",
                "image": "/images/image_2.png",
                "specs": {"Storage": "128GB", "Display": "6.1-inch OLED", "Chip": "A17 Pro"},
            },
            {
                "seller_id": s1.id,
                "category_id": cat_map["watches"],
                "title": "ChronoX Heritage Automatic Watch",
                "brand": "ChronoX",
                "model": "CX-410",
                "description": "Sapphire crystal automatic timepiece with stainless steel case. (Demo listing)",
                "price": 42500.0,
                "stock": 5,
                "verification_status": "UNVERIFIED",
                "trust_summary": "No manufacturer registry linked yet. Request invoice before purchase.",
                "serial": "CRX-410-9901",
                "barcode": "8901234567890",
                "image": "/images/image_3.png",
                "specs": {"Movement": "Automatic", "Water Resistance": "100m", "Glass": "Sapphire"},
            },
            {
                "seller_id": s2.id,
                "category_id": cat_map["shoes"],
                "title": "AirStride Retro High Sneakers",
                "brand": "AirStride",
                "model": "AS-RH-09",
                "description": "Limited edition high-top sneakers listed below average retail price. (Demo listing)",
                "price": 4499.0,
                "stock": 20,
                "verification_status": "SUSPICIOUS",
                "trust_summary": "Risk indicator: unusually low price and unapproved seller awaiting KYC.",
                "serial": "ARS-FLAG-009",
                "barcode": "8909999000012",
                "image": "/images/image_4.png",
                "specs": {"Size Range": "UK 7-11", "Upper": "Synthetic Leather"},
            },
        ]

        for item in demo_products:
            p = Product(
                seller_id=item["seller_id"],
                category_id=item["category_id"],
                title=item["title"],
                brand=item["brand"],
                model=item["model"],
                description=item["description"],
                price=item["price"],
                stock=item["stock"],
                specifications=item["specs"],
                verification_status=item["verification_status"],
                trust_summary=item["trust_summary"],
                is_demo=True,
            )
            db.add(p)
            db.flush()
            db.add(ProductImage(product_id=p.id, url=item["image"], is_primary=True))
            db.add(ProductIdentifier(product_id=p.id, id_type="serial", value=item["serial"]))
            db.add(ProductIdentifier(product_id=p.id, id_type="barcode", value=item["barcode"]))

        # Manufacturer demo registry
        db.add_all([
            ManufacturerRecord(
                brand="Sony",
                model="WH-1000XM5",
                serial_number="SNY-XM5-2026-001",
                barcode="4548736132566",
                registration_status="registered",
                authorized_seller="Aarav Authorized Retail (Demo)",
                source="demo_sony_registry",
            ),
            ManufacturerRecord(
                brand="Apple",
                model="A2848",
                serial_number="APL-15P-2026-884",
                barcode="0194253939821",
                registration_status="registered",
                authorized_seller="Aarav Authorized Retail (Demo)",
                source="demo_apple_registry",
            ),
            ManufacturerRecord(
                brand="AirStride",
                model="AS-RH-09",
                serial_number="ARS-FLAG-009",
                barcode="8909999000012",
                registration_status="flagged",
                source="demo_brand_alerts",
                notes="Flagged in demo registry due to repeated counterfeit reports.",
            ),
        ])

        db.commit()
        print("VERIFAI demo database seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
