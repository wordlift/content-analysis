"""Small English disambiguation and abstention exercise. Run from the repository root."""
import argparse
import json
import re
import time
from pathlib import Path

import httpx

from resolve_pipeline import Mention, WordLiftResolver
from resolve_pipeline.evaluate import canonical_id
from tools.compare import DEMO_URL, checked

CASES = [json.loads(s) for s in Path(__file__).with_name("cases.jsonl").read_text().splitlines()]


def predict(text: str, mention: str, start: int, post=httpx.post) -> str:
    """Link one explicit English span in public text. Return a Wikidata ID or NIL."""
    end = start + len(mention)
    if not mention.strip() or start < 0 or text[start:end] != mention or len(text) > 600:
        raise ValueError("Check offsets and the 600-character limit")
    span = {"text": mention, "start": start, "end": end}
    response = post(DEMO_URL, json={"text": text, "language": "en", "mentions": [span]}, timeout=30)
    response.raise_for_status()
    resolution = WordLiftResolver.parse(Mention(mention, start, end), response.json())
    row = checked([resolution])[0]
    if row["status"] == "unresolved" and row["reason"]:
        return "NIL"
    if row["status"] == "resolved" and row["id"]:
        qid = canonical_id(row["id"])
        if re.fullmatch(r"Q[1-9]\d*", qid):
            return qid
    raise ValueError("Invalid decision")


def score(predictions):
    if set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("Provide exactly one prediction per case")
    pairs = {}
    links = nils = 0
    for c in CASES:
        answer = predictions[c["id"]]
        if not isinstance(answer, str) or not re.fullmatch(r"NIL|Q[1-9]\d*", answer):
            raise ValueError("Use Wikidata QIDs or NIL")
        hit = answer == c["gold"]
        if c["gold"] == "NIL":
            nils += hit
        else:
            links += hit
            pairs.setdefault(c["mention"], []).append(hit)
    return {"correct_links_of_16": links, "both_contexts_of_8": sum(map(all, pairs.values())),
            "correct_nil_of_4": nils, "correct_of_20": links + nils}


def live(cases=CASES, delay=time.sleep, run=predict):
    results = {}
    for i, c in enumerate(cases):
        if i:
            delay(6.5)
        results[c["id"]] = run(c["text"], c["mention"], c["start"])
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="20 public demo requests, about 2 minutes")
    parser.add_argument("--predictions", type=Path, help="Local JSON object mapping case IDs to QIDs or NIL")
    args = parser.parse_args()
    print("Always abstain:", score({c["id"]: "NIL" for c in CASES}))
    if args.predictions:
        print("Supplied predictions:", score(json.loads(args.predictions.read_text())))
    if args.live:
        results = live()
        print(json.dumps(results, sort_keys=True))
        print("WordLift:", score(results))


if __name__ == "__main__":
    main()
