"""One Wikidata search per distinct name, using the public demo's 24-hour cache."""
import json
import time
from urllib.parse import urljoin

import httpx

from examples.discovery.benchmark import CASES, DEMO_URL, score


def first_hit(get=httpx.get, delay=time.sleep):
    answers = {}
    for c in CASES:
        name = c["mention"]
        if name in answers:
            continue
        if answers:
            delay(6.5)
        response = get(urljoin(DEMO_URL, "wikidata-search"), params={"term": name}, timeout=30)
        response.raise_for_status()
        hits = response.json()["search"]
        if not isinstance(hits, list):
            raise ValueError("Malformed search response")
        answers[name] = hits[0]["id"] if hits else "NIL"
    return {c["id"]: answers[c["mention"]] for c in CASES}


if __name__ == "__main__":
    predictions = first_hit()
    print(json.dumps(predictions, sort_keys=True))
    print("Wikidata first hit:", score(predictions))
