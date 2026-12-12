# Which Jordan? A reproducible entity-linking exercise

[Run in Colab](https://colab.research.google.com/github/wordlift/content-analysis/blob/main/examples/discovery/resolve.ipynb) · [Interactive Space](https://huggingface.co/spaces/WordLift/resolve-entity-linking) · [MCP Registry](https://registry.modelcontextprotocol.io/?q=io.github.wordlift%2Fresolve) · [Migration from Azure Entity Linking](https://docs.wordlift.io/developer-resources/resolve/migrate-from-azure-entity-linking/)

The public demo picked the country for both Jordan sentences, even when the Chicago Bulls were mentioned. Compare the two Liverpool cases, where the model did distinguish the club from the city. Inspect individual decisions before using a name as an identity in agent memory.

## Snapshot from 12 December 2026

| Method | Exact QID | Both contexts correct | Correct NIL | Total |
|---|---:|---:|---:|---:|
| [resolve()](wordlift.json) | 10/16 | 2/8 | 4/4 | 14/20 |
| [Wikidata first hit](wikidata.json) | 7/16 | 0/8 | 4/4 | 11/20 |
| Always abstain | 0/16 | 0/8 | 4/4 | 4/20 |

[Cases](cases.jsonl) use the first two contexts of every surface name with distinct IDs in the [English development data](https://github.com/wordlift/content-analysis/blob/1b1ace12069725f65d4f04e4f051571bdfa84cf9/datasets/en_gold.json). Four additional sentences refer to fictional entities outside the intended Wikidata universe. They test abstention on invented referents, not real-world NIL prevalence. The sample is small, deliberately ambiguous and development-only. It cannot establish general superiority or a production accuracy rate.

The model gets the sentence and explicit mention offsets (zero-based Unicode characters, end exclusive). The baseline searches only the mention once per distinct spelling, using the demo's cached English Wikidata search. An empty search counts as NIL. This measures the cost of ignoring context. Extraction is outside scope. Only a correct QID or an expected abstention earns a point. Errors stop scoring. Live services and search rankings can change.

## Reproduce from the repository root

Use Python 3.11 or 3.12. Install with pip install -e . in a virtual environment.

    python -m examples.discovery.benchmark --predictions examples/discovery/wordlift.json
    python -m examples.discovery.benchmark --predictions examples/discovery/wikidata.json

To run live, use public data only. No account or model key is needed. The first command makes 20 requests and the second makes 12, paced 6.5 seconds apart within each run.

    python -m examples.discovery.benchmark --live
    python -m examples.discovery.first_hit

Try another linker by passing a JSON object mapping every case ID to a QID or NIL. Never supply gold labels to the linker. [WordLift run](https://github.com/wordlift/content-analysis/actions/runs/48958908981) · [Baseline run](https://github.com/wordlift/content-analysis/actions/runs/48959165821)

## Agent tools and Postman

    pip install langchain-core==1.9.4 llama-index-core==0.14.26
    python -m examples.discovery.agent_tools

Both wrappers call the same demo. Supply public text only. If a tool returns NIL, ask for more context before storing a fact. Handle a service exception separately.

[Download the Postman collection](https://raw.githubusercontent.com/wordlift/content-analysis/main/examples/discovery/WordLift-Resolve.postman_collection.json) and import the JSON. The first three requests use the free demo. The last three require private local variables accountId and WL_KEY and consume account quota. Never save a key in a shared collection.
