"""Menyisipkan data.json (hasil notebook) ke template.html -> dashboard.html (satu file, tanpa server)."""
import json
d = json.load(open("data.json"))
keep = ["CustomerID", "Segmen", "Recency", "Frequency", "Monetary", "RasioTelat", "Country"]
d["customers"] = [{k: (None if isinstance(c[k], float) and c[k] != c[k] else c[k]) for k in keep} for c in d["customers"]]
payload = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = open("template.html", encoding="utf-8").read().replace("/*__DATA__*/null", payload)
open("dashboard.html", "w", encoding="utf-8").write(html)
print("dashboard.html:", len(html) // 1024, "KB")
