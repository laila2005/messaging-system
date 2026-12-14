"""Access-control regressions: login required, private fields hidden, uploads restricted."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db

engine = create_engine("sqlite:///./test_access.db", connect_args={"check_same_thread": False})
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def _db():
    db = Session()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _db
client = TestClient(app)


def _login(name, phone):
    client.post("/register", json={"username": name, "password": "testpassword", "email": f"{name}@t.io", "phone_number": phone})
    token = client.post("/token", data={"username": name, "password": "testpassword"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_user_lists_need_login():
    assert client.get("/users").status_code == 401
    assert client.get("/users/online").status_code == 401
    assert client.get("/api/link-preview?url=http://127.0.0.1").status_code == 401


def test_user_list_hides_private_fields():
    headers = _login("ac_alice", "9001")
    users = client.get("/users", headers=headers).json()
    assert users and set(users[0]) == {"id", "username", "is_active", "avatar_url"}


def test_contact_sync_respects_hidden_phone():
    a = _login("ac_a", "9101")
    b = _login("ac_b", "9102")
    client.put("/users/me", headers=b, json={"hide_phone_number": True})
    found = client.post("/contacts/sync", headers=a, json={"contacts": ["9101", "9102"]}).json()
    assert found == []


def test_link_preview_blocks_private_hosts():
    headers = _login("ac_lp", "9201")
    for url in ["http://127.0.0.1:1", "http://169.254.169.254/", "http://10.0.0.5", "file:///etc/passwd"]:
        assert client.get("/api/link-preview", params={"url": url}, headers=headers).json() == {}


def test_attachment_type_allowlist():
    headers = _login("ac_up", "9301")
    for name in ["x.html", "x.svg", "x.js", "noext"]:
        res = client.post("/messages/attachment", headers=headers, files={"file": (name, b"<script>1</script>")})
        assert res.status_code == 400
    ok = client.post("/messages/attachment", headers=headers, files={"file": ("v.webm", b"abc")})
    assert ok.status_code == 200


def test_message_requests_enforced():
    a = _login("ac_s", "9401")
    b = _login("ac_r", "9402")
    ids = {u["username"]: u["id"] for u in client.get("/users", headers=a).json()}
    client.put("/users/me", headers=b, json={"require_message_requests": True})
    res = client.post("/messages", headers=a, json={"content": "hi", "recipient_id": ids["ac_r"]})
    assert res.status_code == 403
