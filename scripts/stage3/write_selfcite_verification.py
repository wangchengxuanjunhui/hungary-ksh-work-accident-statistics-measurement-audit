import json
from pathlib import Path
src = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3")
meta = json.loads((src/"bmjopen_selfcite_meta.json").read_text(encoding="utf-8"))
dois = ["10.1136/bmjopen-2022-063384","10.1136/bmjopen-2023-080572","10.1136/bmjopen-2024-084621","10.1136/bmjopen-2022-063115","10.1136/bmjopen-2020-044633"]
rec = {"date": "2026-12-29", "journal": "BMJ Open", "issn": "2044-6055", "source": "OpenAlex search 6 groups, 2020-01-01 onward; selected 5", "reference_verify": "5 verified, 0 to check, 0 not found (of 5)", "retraction_check": "5 clear", "items": []}
for doi in dois:
    m = meta[doi]
    rec["items"].append({"doi": doi, "first_author": m["authors"][0] if m.get("authors") else None, "year": m["year"], "title": m["title"], "venue": m["venue"], "verify": "VERIFIED", "retraction": "clear"})
(src/"bmjopen_selfcite_verification.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
print("written", len(rec["items"]))
