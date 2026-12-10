import os,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
os.environ['APP_DB']=str(Path(tempfile.mkdtemp())/'notused.db')
from app import app,EXAMPLES

def test_specimens():
 c=TestClient(app)
 assert c.get('/').status_code==200
 for k in EXAMPLES: assert c.get('/specimen/'+k).status_code==200
 assert c.get('/specimen/unverified').status_code==404
 assert 'Official GGDS package not installed' in c.get('/').text or '@ggds/css' in c.get('/').text

def test_manifest_search(monkeypatch,tmp_path):
 import json
 import app as module
 path=tmp_path/'static'
 path.mkdir()
 (path/'components.json').write_text(json.dumps({'version':'0.5.0','components':['button','field','table'],'classes':{'ggds-button':['button']}}))
 monkeypatch.setattr(module,'ROOT',tmp_path)
 c=TestClient(module.app)
 text=c.get('/?q=but').text
 assert 'Showing 1.' in text and 'View specimen' in text
 assert 'field</strong>' not in text
 assert '3 components' in text
