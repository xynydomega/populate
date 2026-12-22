from fastapi.testclient import TestClient

import app as appmod
import db as dbmod

with TestClient(appmod.app) as client:
    # start from clean state (remove any persisted prefs from earlier runs)
    with dbmod.connect() as conn:
        conn.execute("DELETE FROM settings")

    # defaults when nothing saved
    r = client.get("/api/settings")
    r.raise_for_status()
    d = r.json()
    assert d["theme"] == "dark", d
    assert d["fontSize"] == "16px", d
    assert "voice" in d, d

    # save -> roundtrip
    payload = {
        "theme": "light",
        "fontFamily": "Georgia, serif",
        "fontSize": "20px",
        "speed": 1.25,
        "voice": "en_US-lessac-medium",
    }
    r = client.put("/api/settings", json=payload)
    r.raise_for_status()
    assert r.json()["ok"] is True

    r = client.get("/api/settings")
    got = r.json()
    assert got == payload, got

    # partial save (only theme changed) -> stored as-is, GET returns it
    r = client.put("/api/settings", json={"theme": "dark", "fontSize": "18px"})
    r.raise_for_status()
    got = client.get("/api/settings").json()
    assert got["theme"] == "dark" and got["fontSize"] == "18px", got

    # settings live in the DB
    assert dbmod.get_settings() == got

    # corrupt legacy prefs file -> migration ignores it, no 500, defaults returned
    with dbmod.connect() as conn:
        conn.execute("DELETE FROM settings")
    pref = appmod.BOOKS_DIR / ".preferences.json"
    pref.write_text("{not json", encoding="utf-8")
    dbmod.migrate_legacy(appmod.BOOKS_DIR)
    r = client.get("/api/settings")
    r.raise_for_status()
    got = r.json()
    assert got["theme"] == "dark", got
    assert not pref.exists(), "corrupt legacy file should be cleaned up"

    # valid legacy prefs file -> migrated into the DB
    import json as _json

    pref.write_text(_json.dumps(payload), encoding="utf-8")
    dbmod.migrate_legacy(appmod.BOOKS_DIR)
    assert not pref.exists()
    assert dbmod.get_settings() == payload, dbmod.get_settings()
    got = client.get("/api/settings").json()
    assert got == payload, got

    # cleanup: clear settings so later runs start fresh
    with dbmod.connect() as conn:
        conn.execute("DELETE FROM settings")

print("ALL B4 TESTS PASSED")
