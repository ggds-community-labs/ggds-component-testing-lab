"""Fast integration checks for hosted-mode protections and backend journeys."""
import os
import re
import secrets

from fastapi.testclient import TestClient

HOST = "preview.example.invalid"
ORIGIN = f"https://{HOST}"
os.environ.update(RENDER_EXTERNAL_HOSTNAME=HOST, GGDS_PREVIEW_LOCAL="0")
for key in ("GGDS_PREVIEW_CODE", "GGDS_PREVIEW_SIGNING", "GGDS_REVIEWER_PASSWORD", "APP_RATE_SECRET"):
    os.environ[key] = secrets.token_urlsafe(32)
from preview_hub import app as hub  # noqa: E402
from preview_hub.blob_state import Conflict, snapshot  # noqa: E402

class VersionedFake:
    def __init__(self):
        self.data = {}
        self.reject_next = False

    def read(self, slug):
        return self.data.get(slug, (None, None))

    def write(self, slug, data, etag):
        old_data, old_tag = self.read(slug)
        if self.reject_next or old_tag != etag:
            self.reject_next = False
            raise Conflict()
        self.data[slug] = (data, str(int(old_tag or "0") + 1))

hub.secure_store = VersionedFake()
hub.seeds = {name:snapshot(m.DB_PATH) for name,m in hub.cores.items()}
app = hub.app

client = TestClient(app, base_url=ORIGIN, follow_redirects=False)
assert client.get("/").status_code == 303
assert client.get("/reporter/staff/reports").status_code == 303
assert client.post("/reporter/report", data={}).status_code == 403
assert client.get("/", headers={"Host":"elsewhere.example.invalid"}).status_code == 400

def post(path, data, *, status=303):
    response = client.post(path, data=data, headers={"Origin":ORIGIN})
    assert response.status_code == status, (path.partition("/track")[0], response.status_code)
    return response

cookie = post("/access/", {"code":os.environ["GGDS_PREVIEW_CODE"]}).headers["set-cookie"]
assert all(x in cookie for x in ("__Host-ggds-preview=", "HttpOnly", "Secure", "SameSite=strict"))
for slug in ("reporter", "scholarships", "data", "volunteer", "components", "skill"):
    assert client.get(f"/{slug}/").status_code == 200
hub.secure_store.reject_next = True
post("/reporter/report", {"category":"Road", "title":"Discarded preview report",
     "description":"Synthetic report that must not be confirmed.", "location":"Demo District"}, status=409)
assert "Discarded preview report" not in client.get("/reporter/").text
test_report = post("/reporter/report", {"category":"Road", "title":"Synthetic road report",
                   "description":"Synthetic road report for QA.", "location":"Demo District"})
receipt = test_report.headers["location"]
assert receipt.startswith("/reporter/track/") and "pending" in client.get(receipt).text
assert "Synthetic road report" not in client.get("/reporter/").text
assert client.get("/reporter/staff/reports").status_code == 401

def csrf(html):
    return re.search('name="csrf" value="([^"]+)"', html).group(1)

signin = client.get("/reporter/staff/login")
assert "Path=/reporter/staff" in signin.headers["set-cookie"]
post("/reporter/staff/login", {"csrf":csrf(signin.text), "username":"preview-reviewer",
                              "password":os.environ["GGDS_REVIEWER_PASSWORD"]})
assert client.get("/reporter/staff/audit").status_code == 403
listing = client.get("/reporter/staff/reports")
assert "Synthetic road report" in listing.text
report_link = re.search(r'href="(/reporter/staff/reports/\d+)">Synthetic road report', listing.text).group(1)
form = client.get(report_link)
post(report_link+"/decision", {"csrf":csrf(form.text), "status":"verified", "note":"Synthetic evidence reviewed."})
assert "verified" in client.get(receipt).text
assert "Synthetic road report" in client.get("/reporter/").text

for slug, path, fields, message in (
    ("scholarships","/apply/1",{"alias":"Test Applicant","statement":"Synthetic scholarship application for QA."}, "Application received"),
    ("volunteer","/join/1",{"alias":"Test Volunteer","motivation":"Synthetic volunteer interests."}, "Registration received"),
):
    assert client.get(f"/{slug}{path}").status_code == 200
    if slug == "scholarships":
        assert "Review your application" in post(f"/{slug}{path}/review", fields, status=200).text
    loc = post(f"/{slug}{path}", fields).headers["location"]
    assert loc.startswith(f"/{slug}/track/") and message in client.get(loc).text
assert client.get("/data/data/1?q=Demo%20North").status_code == 200
csv = client.get("/data/data/1/export.csv?q=Demo%20North").text
assert csv.count("Demo North") == 2 and "Demo South" not in csv
assert client.get("/components/specimen/button").status_code == 200
assert "Official GGDS package not installed" not in client.get("/components/").text
assert client.get("/skill/").status_code == 200
assert set(hub.secure_store.data) == {"reporter", "scholarships", "volunteer"}
assert len({data for data, _ in hub.secure_store.data.values()}) == 3
post("/logout/", {"ignored":"1"})
assert client.get(receipt).status_code == 303
print("Hosted-mode HTTP checks passed for access controls and all six destinations.")
