"""Emit only the runtime files as a Vercel inline deployment manifest."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
hub = ROOT / "preview_hub"
vendor = hub / "vendor"
files = {
    "app.py": b"from preview_hub.app import app\n",
    "preview_hub/__init__.py": b"",
    "preview_hub/vendor/__init__.py": b"",
    "vercel.json": b'{"framework":"fastapi","functions":{"app.py":{"includeFiles":"preview_hub/**"}}}',
}
for path in [ROOT / "requirements.txt", hub / "app.py", hub / "sources.json", hub / "blob_state.py", hub / "showcase.py", hub / "showcase.css", hub / "showcase.ggds.css"]:
    files[str(path.relative_to(ROOT))] = path.read_bytes()
for application in ("reporter", "scholarships", "data", "volunteer", "components"):
    folder = vendor / application
    for path in folder.iterdir():
        if path.is_file() and path.name in {"__init__.py", "app.py", "core.py", "moderation.py", "LICENSE"}:
            files[str(path.relative_to(ROOT))] = path.read_bytes()
    for path in (folder / "static").iterdir():
        if path.is_file() and (path.name in {"app.css", "ggds.min.css", "components.json",
                                              "studio.js", "studio.css"} or
                               (path.name.startswith(("studio-icon-", "studio-")) and path.suffix == ".svg")):
            files[str(path.relative_to(ROOT))] = path.read_bytes()
for path in sorted((vendor / "components/docs/licenses").glob("GGDS-*-0.5.0.txt")):
    files[str(path.relative_to(ROOT))] = path.read_bytes()
skill_docs = vendor / "skill/docs/studio.json"
if skill_docs.is_file():
    files[str(skill_docs.relative_to(ROOT))] = skill_docs.read_bytes()
print(json.dumps([{"file":file,"data":base64.b64encode(content).decode(),"encoding":"base64"}
                  for file, content in files.items()]))
