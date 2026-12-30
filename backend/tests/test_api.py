from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_products_list():
    r = client.get("/api/products")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert len(data["items"]) >= 1


def test_verify_serial_verified():
    r = client.post("/api/verify/serial", json={"serial_number": "SNY-XM5-2026-001"})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "VERIFIED"
    assert data["certificate"] is not None


def test_verify_serial_flagged():
    r = client.post("/api/verify/serial", json={"serial_number": "ARS-FLAG-009"})
    assert r.status_code == 200
    assert r.json()["status"] == "SUSPICIOUS"


def test_verify_serial_unknown():
    r = client.post("/api/verify/serial", json={"serial_number": "UNKNOWN-999999"})
    assert r.status_code == 200
    assert r.json()["status"] == "UNVERIFIED"


def test_assistant_english_and_tamil():
    r1 = client.post("/api/assistant/chat", json={"message": "How do you verify products?", "language": "en"})
    assert r1.status_code == 200
    assert r1.json()["grounded_in_catalog"] is True

    r2 = client.post("/api/assistant/chat", json={"message": "சரிபார்ப்பு எப்படி?", "language": "ta"})
    assert r2.status_code == 200
    assert r2.json()["language"] == "ta"


def test_auth_login_demo_customer():
    r = client.post("/api/auth/login", json={"email": "customer@verifai.demo", "password": "Customer@123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_admin_dashboard_and_sellers():
    r1 = client.get("/api/admin/dashboard")
    assert r1.status_code == 200
    assert "analytics" in r1.json()
    r2 = client.get("/api/admin/sellers")
    assert r2.status_code == 200
    assert len(r2.json()["items"]) >= 1


def test_certificate_lookup_from_serial():
    v = client.post("/api/verify/serial", json={"serial_number": "SNY-XM5-2026-001"}).json()
    cert_uid = v["certificate"]["certificate_uid"]
    r = client.get(f"/api/certificates/{cert_uid}")
    assert r.status_code == 200
    assert r.json()["certificate_uid"] == cert_uid


def test_authenticated_cart_wishlist_and_reviews():
    token = client.post(
        "/api/auth/login",
        json={"email": "customer@verifai.demo", "password": "Customer@123"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    assert client.post("/api/wishlist", json={"product_id": 1}, headers=headers).status_code == 201
    assert client.get("/api/wishlist", headers=headers).status_code == 200
    assert client.post("/api/cart", json={"product_id": 1, "quantity": 1}, headers=headers).status_code == 200
    assert client.post("/api/products/1/reviews", json={"rating": 5, "comment": "Verified test review"}, headers=headers).status_code == 201
    assert client.get("/api/notifications", headers=headers).status_code == 200

