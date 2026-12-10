import json

from fastapi.testclient import TestClient

import app as module

def test_specimens_and_patterns():
    c = TestClient(module.app)
    assert c.get('/').status_code == 200
    for key in module.SPECS:
        assert c.get('/specimen/' + key).status_code == 200
    for key in module.PATTERNS:
        assert c.get('/studio/pattern/' + key).status_code == 200
    assert c.get('/specimen/unverified').status_code == 404
    assert c.get('/studio/pattern/unverified').status_code == 404
    assert c.get('/static/studio.js').status_code == 200

def test_gallery_is_server_rendered_and_bounds_query(monkeypatch, tmp_path):
    path = tmp_path / 'static'
    path.mkdir()
    (path / 'components.json').write_text(json.dumps({
        'version':'0.5.0', 'components':['button','field','table'],
    }))
    monkeypatch.setattr(module, 'ROOT', tmp_path)
    c = TestClient(module.app)
    full = c.get('/').text
    assert '<script' not in full and '@ggds/css@0.5.0' in full
    filtered = c.get('/?q=but').text
    assert 'href="/specimen/button"' in filtered
    assert 'href="/specimen/field"' not in filtered
    assert '3 components' in filtered
    assert 'No visual specimens match' in c.get('/?q=A-not-a-component').text
    assert c.get('/?q=' + 'x' * 61).status_code == 422

def test_studio_is_same_origin_and_limits_personal_information():
    c = TestClient(module.app)
    r = c.get('/studio/')
    assert r.status_code == 200 and '<script defer src="/static/studio.js">' in r.text
    assert "default-src 'self'" in r.headers['Content-Security-Policy']
    assert 'frame-ancestors' in r.headers['Content-Security-Policy']
    assert 'Use fictional text' in r.text and 'Not synced to an account' in r.text
    assert 'data-sample-form' in r.text
