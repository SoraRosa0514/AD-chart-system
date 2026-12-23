"""环境与最小骨架冒烟测试。"""
import sqlite3

from app import create_app


def test_index_renders():
    app = create_app({"TESTING": True})
    resp = app.test_client().get("/")
    assert resp.status_code == 200
    assert "老年痴呆量表输入系统" in resp.get_data(as_text=True)


def test_healthz():
    app = create_app({"TESTING": True})
    data = app.test_client().get("/healthz").get_json()
    assert data["status"] == "ok"
    assert data["python_version"].startswith("3.12.")
    assert data["flask_version"] == "3.1.3"
    assert data["jinja2_version"] == "3.1.6"


def test_sqlite_strict_and_json():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT) STRICT")
    assert con.execute("SELECT json_valid('{\"a\": 1}')").fetchone()[0] == 1
    con.close()
