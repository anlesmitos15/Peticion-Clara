from baseline.app import create_app

def test_initial_list(tmp_path):
    app = create_app(tmp_path / "before.sqlite")
    r = app.test_client().get("/api/peticiones?q=ACA-00001")
    assert r.status_code == 200
    assert len(r.json) == 1
