from app import app


def test_index():
    res = app.test_client().get("/")
    assert res.status_code == 200
    assert res.get_json()["message"] == "Hello from Flask on EKS, déployé par Argo CD"


def test_healthz():
    res = app.test_client().get("/healthz")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_square():
    res = app.test_client().get("/square/12")
    assert res.status_code == 200
    assert res.get_json() == {"number": 12, "square": 144}


def test_square_rejects_text():
    assert app.test_client().get("/square/abc").status_code == 404
