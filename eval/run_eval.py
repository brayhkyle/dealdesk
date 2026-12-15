"""Measure DealDesk against the labeled email set.

  python eval/run_eval.py --backend rules
  python eval/run_eval.py --backend llm --split test

Writes eval/results_<backend>_<split>.md and prints the summary.
LLM answers are cached in eval/cache/ so re-running costs nothing
until you change the prompt or model.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dealdesk.brand_check import check_brand  # noqa: E402
from dealdesk.schemas import Email, Triage  # noqa: E402
from dealdesk import rules  # noqa: E402

CATS = ["deal", "routine", "spam", "scam"]
FIELDS = ["brand", "creator", "deliverables", "rate_usd", "usage_rights_days", "paid_ads", "exclusivity_days", "deadline"]


def load(split):
    rows = [json.loads(l) for l in (ROOT / "data" / "emails.jsonl").open()]
    return [r for r in rows if split == "all" or r["split"] == split]


def to_email(r):
    return Email(id=r["id"], sender=r["from"], reply_to=r.get("reply_to"), subject=r["subject"], body=r["body"])


def run_triage(email, backend):
    check = check_brand(email)
    if backend == "rules":
        return rules.triage(email, check)
    from dealdesk import ai, llm
    # The cache key covers everything that changes the answer: prompt, model and output schema.
    schema = json.dumps(Triage.model_json_schema(), sort_keys=True)
    key = hashlib.sha1((ai.TRIAGE_SYSTEM + llm.DEFAULT_MODEL + schema).encode()).hexdigest()[:10]
    cache = ROOT / "eval" / "cache" / key / f"{email.id}.json"
    if cache.exists():
        return Triage.model_validate_json(cache.read_text())
    tri = ai.triage(email, check)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(tri.model_dump_json())
    return tri


def show(v):
    return {k: n for k, n in v.items() if n} if isinstance(v, dict) else v


def same(field, got, want):
    if field in ("brand", "creator"):
        return (got or "").strip().lower() == (want or "").strip().lower()
    if field == "exclusivity_days":
        return (got or None) == (want or None)  # "none" and 0 mean the same thing
    return got == want


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["rules", "llm"], default="rules")
    ap.add_argument("--split", choices=["dev", "test", "holdout", "all"], default="all")
    args = ap.parse_args()

    rows = load(args.split)
    confusion = Counter()
    field_hits, field_total = Counter(), 0
    failures = []

    for i, r in enumerate(rows, 1):
        want = r["label"]["category"]
        tri = run_triage(to_email(r), args.backend)
        got = tri.category
        confusion[(want, got)] += 1
        if args.backend == "llm":
            print(f"\r{i}/{len(rows)}", end="", file=sys.stderr)
        if got != want:
            failures.append({"id": r["id"], "want": want, "got": got, "subject": r["subject"],
                             "hard": r.get("hard"), "why": "; ".join(tri.reasons)[:160]})
            continue
        if want == "deal":
            field_total += 1
            pred = tri.terms.model_dump() if tri.terms else {}
            for f in FIELDS:
                if same(f, pred.get(f), r["label"]["terms"][f]):
                    field_hits[f] += 1
                else:
                    failures.append({"id": r["id"], "want": f"{f}={show(r['label']['terms'][f])}", "got": f"{f}={show(pred.get(f))}",
                                     "subject": r["subject"], "hard": r.get("hard"), "why": "field mismatch"})
    print(file=sys.stderr)

    n = len(rows)
    correct = sum(confusion[(c, c)] for c in CATS)
    lines = [f"# DealDesk eval: backend={args.backend}, split={args.split}, n={n}", "",
             f"**Category accuracy: {correct}/{n} = {correct / n:.0%}**", ""]

    scams = sum(confusion[("scam", g)] for g in CATS)
    caught = confusion[("scam", "scam")]
    false_alarms = sum(confusion[(w, "scam")] for w in CATS if w != "scam")
    lines += [f"- Scams caught: {caught}/{scams}" + (f" ({caught / scams:.0%})" if scams else ""),
              f"- Real emails wrongly flagged as scam: {false_alarms}", ""]

    lines += ["| category | precision | recall | n |", "|---|---|---|---|"]
    for c in CATS:
        tp = confusion[(c, c)]
        pred = sum(confusion[(w, c)] for w in CATS)
        actual = sum(confusion[(c, g)] for g in CATS)
        p = f"{tp / pred:.0%}" if pred else "-"
        rc = f"{tp / actual:.0%}" if actual else "-"
        lines.append(f"| {c} | {p} | {rc} | {actual} |")

    lines += ["", "Confusion matrix (rows = true, columns = predicted):", "",
              "| true \\ pred | " + " | ".join(CATS) + " |", "|---" * (len(CATS) + 1) + "|"]
    for w in CATS:
        lines.append(f"| {w} | " + " | ".join(str(confusion[(w, g)]) for g in CATS) + " |")

    if field_total:
        lines += ["", f"Deal-term extraction (on {field_total} deals classified correctly):", "",
                  "| field | accuracy |", "|---|---|"]
        for f in FIELDS:
            lines.append(f"| {f} | {field_hits[f] / field_total:.0%} |")
        all_fields = sum(field_hits.values()) / (field_total * len(FIELDS))
        lines.append(f"| **all fields** | **{all_fields:.0%}** |")

    lines += ["", f"## Failures ({len(failures)})", "", "| id | expected | got | subject | hard case | model's reason |",
              "|---|---|---|---|---|---|"]
    for f in failures:
        lines.append(f"| {f['id']} | {f['want']} | {f['got']} | {f['subject'][:50]} | {f['hard'] or ''} | {f['why']} |")

    report = "\n".join(lines) + "\n"
    out = ROOT / "eval" / f"results_{args.backend}_{args.split}.md"
    out.write_text(report)
    print(report)
    print(f"saved {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
