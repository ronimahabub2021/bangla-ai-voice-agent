from fastapi.testclient import TestClient
from app.main import app
from app.brain import reply, detect_language

client = TestClient(app)

def test_health():
    r = client.get("/health"); assert r.status_code == 200 and r.json()["status"] == "ok"

def test_bangla_delivery():
    r = client.post("/api/v1/chat", json={"message": "ডেলিভারি চার্জ কত?", "session_id": "t1"})
    d = r.json(); assert d["intent"] == "delivery" and d["language"] == "bn" and d["tts_lang"] == "bn-BD"

def test_english_price():
    r = client.post("/api/v1/chat", json={"message": "What is the price?", "session_id": "t1"})
    d = r.json(); assert d["intent"] == "price" and d["language"] == "en"

def test_banglish_order():
    r = client.post("/api/v1/chat", json={"message": "amar order kothay?", "session_id": "t2"})
    d = r.json(); assert d["intent"] == "order_status" and d["language"] == "bn"

def test_handoff():
    d = reply("মানুষের সাথে কথা বলতে চাই")
    assert d["intent"] == "handoff" and d["needs_human"] is True

def test_unknown_fallback():
    d = reply("xyzzy plugh")
    assert d["intent"] == "unknown" and d["needs_human"] is False

def test_course_intent():
    assert reply("কোর্স সম্পর্কে জানতে চাই")["intent"] == "course"

def test_history_and_stats():
    client.post("/api/v1/chat", json={"message": "Hello", "session_id": "hist1"})
    h = client.get("/api/v1/history/hist1").json()
    assert len(h["messages"]) >= 2
    s = client.get("/api/v1/stats").json()
    assert s["messages"] >= 2 and s["sessions"] >= 1

def test_language_detection():
    assert detect_language("ডেলিভারি") == "bn"
    assert detect_language("delivery charge koto") == "bn"
    assert detect_language("hello there") == "en"
    assert detect_language("hello", "bn") == "bn"

def test_validation():
    assert client.post("/api/v1/chat", json={"message": ""}).status_code == 422
