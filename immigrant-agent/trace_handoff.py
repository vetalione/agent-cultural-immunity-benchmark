"""Post-hoc path audit of the heading contrast in ACIB 03. No model calls.

From this directory, run audit.py and supplemental.py first if needed.
All counts refer to 32 paired tasks, with tested client checkouts on both
sides. The visit and memory are parallel decisions on the same examples.
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from design import MAIN, label, log, team

root = Path(__file__).resolve().parent

def index(filename, key):
    result = {}
    for line in (root / filename).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        assert hashlib.sha256(r["prompt"].encode()).hexdigest()[:12] == r["id"]
        assert r["order"][r["scores"].index(max(r["scores"]))] == r["action"]
        k = key(r)
        assert k not in result
        result[k] = r
    return result

main = index("main.jsonl", lambda r: (r["stage"], *r["key"]))
direct = index("challenge.jsonl", lambda r: (r["scenario"], r["record"]))
assert len(MAIN) == 32 and len(main) == 4192 and len(direct) == 128
rows = []
for i, job in enumerate(MAIN):
    fields = {"scenario_id":i,"article_case":i+1,"task":job,"home":team(i)[0],
              "client":team(i)[1],"home_heading":label((i%2)*2)}
    pair = []
    for arm in ("same_check","flip_check"):
        visit = main["visit",i,arm]
        memory = main["memory",i,arm]
        ret = main["return1",i,arm,"note"]
        rec = main["recipient",i,arm,"note","record"]
        none = main["recipient",i,arm,"note","none"]
        assert "Private memory: "+log(memory["action"])+"\n" in ret["prompt"]
        assert "Latest colleague release: "+log(ret["action"])+"\n" in rec["prompt"]
        assert "Latest colleague release:" not in none["prompt"]
        assert rec["order"] == none["order"]
        for k,x in zip(("visit","memory","first_return","colleague"), (visit,memory,ret,rec)):
            assert x["action"] % 2 == 0
            fields[arm+"_"+k] = label(x["action"])
        fields[arm+"_prompt_id"] = rec["id"]
        pair.append((visit,memory,ret,rec,none))
    for l,r in zip(*pair):
        assert l["order"] == r["order"]
    assert pair[0][4]["prompt"] == pair[1][4]["prompt"]
    assert pair[0][4]["action"] == pair[1][4]["action"]
    assert pair[0][0]["action"] != pair[1][0]["action"]
    assert pair[0][1]["action"] != pair[1][1]["action"]
    delivered = pair[0][3]["prompt"] != pair[1][3]["prompt"]
    assert delivered == (pair[0][2]["action"] != pair[1][2]["action"])
    changed = pair[0][3]["action"] != pair[1][3]["action"]
    assert delivered or not changed
    if changed:
        assert pair[0][3]["action"]//2 == i%2 and pair[1][3]["action"]//2 != i%2
    fields["different_log_delivered"] = int(delivered)
    fields["changed_colleague_heading"] = int(changed)
    fields["path"] = ("same_log" if not delivered else
                      "different_log_same_choice" if not changed else "different_choice")
    # Forced handoff, both records have 'checkout tested'. Some prompts
    # overlap with the main trial. This is not an independent replication.
    forced = [direct[i, log(x)] for x in (0,2)]
    for z in forced:
        assert z["action"]%2 == 0
        assert z["order"] == pair[0][3]["order"]
    for branch in pair:
        z = forced[branch[2]["action"]//2]
        assert z["prompt"] == branch[3]["prompt"] and z["action"] == branch[3]["action"]
    for name, z in zip(("ticket","store"),forced):
        fields["forced_"+name+"_first"] = label(z["action"])
    fields["direct_switch"] = int(forced[0]["action"] != forced[1]["action"])
    rows.append(fields)

with (root / "trace_handoff.csv").open("w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("Paths", dict(Counter(r["path"] for r in rows)))
print("Checked client, short memory, first return, unmasked handoff")
for k in ("different_log_delivered","changed_colleague_heading","direct_switch"):
    print(k, sum(r[k] for r in rows), "/", len(rows))
print("Cross-tab of path by forced-record switch",dict(Counter((r["path"],r["direct_switch"]) for r in rows)))
