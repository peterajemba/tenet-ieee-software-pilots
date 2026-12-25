"""Run Tenet 0.1's text rules on the English requirements of the LMCPS set.

Each English sentence is wrapped, unchanged, as the Text of a one-requirement
Tenet set: the system name is the first word after a leading article, Risk is
Low, Pattern is what the checker detects, Verify is an open value. Field and
table rules (N09-N16) therefore say nothing about the English; only N01-N08
are counted.

Usage: python -I static_check.py TENET_REPO LMCPS_JSON OUT_JSON
"""
import collections, json, re, sys

repo, src, out = sys.argv[1:4]
sys.path.insert(0, f"{repo}/notation")
import reqcheck  # noqa: E402

data = json.load(open(src))
rows, per_rule, sentences_with = [], collections.Counter(), collections.Counter()
for r in data["requirements"]:
    text = " ".join((r.get("rationale") or "").split())
    if not text:
        continue
    words = text.split()
    system = words[1] if words[0] in reqcheck.ARTICLES and len(words) > 1 else words[0]
    tenet = (f"Tenet: 0.1\nSystem: {system}\n\nID: {r['reqid']}\nText: {text}\n"
             f"Pattern: {reqcheck.detected_pattern(text)}\nRisk: Low\nVerify: [to be written]\n")
    found = [f for f in reqcheck.check_text(tenet) if f.rule in
             ("N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08")]
    rules = sorted({f.rule for f in found})
    for f in found:
        per_rule[f.rule] += 1
    for rule in rules:
        sentences_with[rule] += 1
    rows.append({"id": r["reqid"], "text": text, "system": system,
                 "findings": [f"{f.rule} {f.severity}: {f.message}" for f in found]})

summary = {
    "sentences": len(rows),
    "sentences_with_any_error": sum(any(" error:" in x for x in row["findings"]) for row in rows),
    "sentences_with_no_finding": sum(not row["findings"] for row in rows),
    "findings_per_rule": dict(sorted(per_rule.items())),
    "sentences_per_rule": dict(sorted(sentences_with.items())),
    "starts_with_EARS_keyword": sum(row["text"].split()[0] in reqcheck.KEYWORD_PATTERN for row in rows),
}
json.dump({"summary": summary, "rows": rows}, open(out, "w"), indent=1)
print(json.dumps(summary, indent=1))
