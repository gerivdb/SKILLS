import json
import urllib.request

resp = urllib.request.urlopen("http://127.0.0.1:9222/json/list", timeout=10)
data = json.loads(resp.read())
for t in data:
    print("id=" + t["id"] + " type=" + t["type"] + " title=" + str(t.get("title", "?"))[:40] + " url=" + str(t.get("url", "?"))[:80])