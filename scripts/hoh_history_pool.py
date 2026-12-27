"""Extract original HoH observations only. Row numbers refer to the pinned README release."""
import json
from build_hoh_stream import RAW, ROOT, pq, versions, usable

out = ROOT / "results" / "hoh-history"
out.mkdir(parents=True, exist_ok=True)
rows = {}
for i, r in enumerate(pq.read_table(RAW).to_pylist()):
    if len(r["outdated_infos"]) < 2 or not usable(vs := versions(r)):
        continue
    rows[i] = dict(title=r["document"]["title"], question=r["question"],
                   observations=[[v["date"], v["answer"]] for v in vs])
(out / "pool.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf8")
print(len(rows))
