# Entity linking compared, 12 December 2026

resolve() and four other services on two suites, scored with one rule by
[`tools/compare.py`](../../tools/compare.py): an answer counts only when its
Wikidata ID equals the gold ID.

| Suite | Documents | Mentions | What it is |
| --- | --- | --- | --- |
| [VoxEL](voxel/summary.md) | 75 | 1,005 | The same 15 VoxEurop news articles in German, English, Spanish, French and Italian, strict version (persons, organisations, places). Nobody here tuned on it. |
| [Development sets](dev/summary.md) | 126 | 351 | Our six gold sets in [`datasets/`](../../datasets/): short sentences built around ambiguous names. resolve() is developed on them, so they favour it. |

## Results

F1 (precision and recall in each `summary.md`):

| System | Mentions | VoxEL | Development sets |
| --- | --- | --- | --- |
| resolve() | given | 91.8 | 92.4 |
| resolve() | found by the service | 90.2 | 93.0 |
| Google Cloud Natural Language | found by the service | 89.9 | 89.5 |
| Dandelion | found by the service | 85.7 | 92.0 |
| Entity-Fishing | given | 77.7 | 80.1 |
| Wikidata search, first hit | the name alone | 75.5 | 82.3 |

`summary.md` has the tables, per-language F1, resolve()'s decision paths and
the head to head per mention; `report.json` has every number.

## How they ran

- resolve(): the WordLift API, release 0.7.0, on 12 December 2026. "Given": the
  gold spans; "found": the text alone, at the default threshold. Two releases
  went live that day, and each was run:
  - 0.6.0: the ranker reads a mention's candidates in two passes, a first few
    and the rest only when none of them is a confident answer (about half the
    ranking work per request). "Found" on VoxEL went from 89.3 on
    [8 December](../2026-12-08/) to 89.7 (839 to 842 correct links, 35 to 31
    wrong).
  - 0.7.0: names are read from a lower recogniser score in German too, as in
    the other languages since 8 December. German capitalises every noun, so
    there a name is told from a common noun by the English label of the entity
    it links to ("Buddenbrooks" stays, "Krieg", war, does not). "Found" on
    VoxEL goes from 89.7 to 90.2 (842 to 851 correct links, 31 wrong on both
    sides); all nine new links are in the German articles (82.5 to 85.5).
  "Given" on VoxEL and both figures on the development sets are unchanged by
  either release. No rule or threshold was chosen on VoxEL. A check on
  7 December had shown that German names were being missed there, which is why
  German was looked at; the rule itself was fixed before its output on VoxEL
  was read. The files here are the run on 0.7.0.
- Google Cloud Natural Language v1 `analyzeEntities`, Dandelion `datatxt-nex`
  (default `min_confidence` 0.6) and the Wikidata first hit (`wbsearchentities`
  in the document's language) on 18 October 2026; Entity-Fishing 0.0.6 run
  locally on its February 2025 data, given the spans, on 19 October 2026.
  Their answers are the ones recorded then; only resolve() was run again.
  Azure Entity Linking was not tested: it retires on 1 September 2028.
- Services that find their own mentions get the benefit of the doubt: a link on
  the gold span counts right or wrong, a link on an overlapping span counts only
  when it is right. Wikipedia answers, and VoxEL's Wikipedia labels, are mapped
  to Wikidata. A few VoxEL labels follow Wikipedia's 2018 articles rather than
  today's Wikidata items (Britain, Twitter); they are scored as written.
- The development sets are small: within one language, differences under about
  five points are noise.

## Reproduce

```bash
make setup
python tools/compare.py --datasets datasets --out results/dev
python tools/voxel.py --out results/voxel
python tools/compare.py --datasets results/voxel --out results/voxel-run
```

Each run uses the services you have keys for (see the README section
"Against other services") and lists the others. Services change; your numbers
are a new measurement, not a check of these.

## VoxEL

Henry Rosales-Méndez, Aidan Hogan and Barbara Poblete, "VoxEL: A Benchmark
Dataset for Multilingual Entity Linking", ISWC 2018,
[dataset](https://users.dcc.uchile.cl/~hrosales/VoxEL.html), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `tools/voxel.py`
downloads it and converts it; the three annotations per language with no
Wikipedia article (NotInLexico) are left out.
