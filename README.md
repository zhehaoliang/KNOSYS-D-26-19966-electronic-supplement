# Electronic supplement for KNOSYS-D-26-19966

Reproducibility artifacts for the manuscript submitted to *Knowledge-Based Systems*:

> **Diagnosing Disagreement Observability Collapse in LLM Knowledge Verification: A Matched Test of Task-Aligned Views**
> Manuscript ID: KNOSYS-D-26-19966
> Authors: Zhehao Liang, Lu Liu, Tao Peng (corresponding)

This package is the electronic supplement referenced in the manuscript's *Data availability* statement. It contains the evaluation protocol and prompt templates, executable implementations of every reported metric, aggregate replay drivers, the frozen aggregate tables behind each reported number, and per-file SHA-256 checksums.

## Quick start

```bash
pip install -r requirements.txt        # Python 3.11+, NumPy 2.3+
python replay_all.py                   # verifies the manifest and replays all aggregates
```

`replay_all.py` exits non-zero if any archived value fails to reproduce. Expected tail of a successful run:

```
Reproduced 108 within-service estimates and 72 cross-service estimates and intervals (1e-12 tolerance).
Public Qwen subset: 1017 positions, 1016 complete, 8136 case-configurations
Verified 80 arm-layer rows, one missing case, 162000 historical capacity points, 165 historical crossovers and 60 common-panel crossovers.
All requested checks passed.
```

Integrity of every shipped file can be checked independently against `SHA256SUMS.txt`.

## What is in the package

| Path | Contents |
| --- | --- |
| `protocol/` | Exact task-aligned prompt templates, KG600 prompt documentation, frozen label parser, prospective support parser and templates |
| `aggregate_replay/` | Aggregate replay drivers and the archived tables they reproduce |
| `official_qwen_ssn/` | Official Qwen subset and the SSN component package (108 within-service and 72 cross-service estimates with intervals) |
| `prediction_replay/` | Reference-input replay for the published evaluation splits, plus `PUBLIC_ID_PROVENANCE.json` recording upstream source and SHA-256 of every referenced record key |
| `tables/` | Display tables corresponding to the numbered electronic tables in the manuscript |
| `ssn_evidence_addenda/` | Historical capacity addenda and the protocol errata trail |

## Reproducibility scope

- Fully reproducible offline: every reported aggregate, interval, contrast, transition rate and capacity statistic, from the shipped numeric inputs, without calling any model provider.
- Reproducible with public reference inputs: the AVeriTeC and KG600 replays, which require the two pinned upstream releases listed in `prediction_replay/README.md`.
- Not redistributed: raw third-party commercial LLM API response journals (provider terms of service), unpublished SSN case contents, and the AVeriTeC / KG600 / FB15k-237 source corpora. Provenance, record keys and upstream license guidance are provided instead.

Details for the historical aggregate arithmetic, the matched HCOMP arithmetic, the HCOMP recovery recalculation and the temperature checker are given below.

## Historical aggregate replay

Extract the archive and run `python replay_all.py` with Python 3.11 or newer and NumPy 2.3. The runner verifies the manifest, runs the historical archives in separate temporary directories, and replays the official Qwen and DeepSeek comparisons from the shipped aggregate inputs.

- Historical aggregate arithmetic regenerates five CSVs, including 76 risk rows and 28 paired comparisons.
- Matched HCOMP arithmetic recalculates eight arm results and eight contrasts. Four-route arithmetic reproduces four CSVs, including leave-one-route-out predictions.
- HCOMP recovery recalculates 12 arm rows, 60 partitions, and 216 point differences. The prompt-position archive supplies complete exploratory summaries.
- The temperature checker recalculates 54 point contrasts and verifies 96 transition rows. The alternate-construction archive supplies reference tables and protocol templates.
- S57, S58, S59, and S93 display CSVs reproduce values at the printed precision. S75–S77 are full-precision aggregate records. Electronic table IDs preserve the archived numbering.

The protocol folder contains exact R3 templates, KG600 prompt documentation, the frozen R3 label parser, and the prospective support parser with its templates. Separate controlled component packages regenerate 232 HCOMP and 54 historical temperature interval results. The historical archives in this ZIP contain stored endpoints where indicated. The official SSN component package in this ZIP regenerates 108 within-service comparisons and 72 direct interactions, including intervals.

The three AVeriTeC cross-fit CSVs report archived aggregate metrics, paired contrasts and within-fold sensitivity. They contain no case identifiers or fold assignments.

## Public-key prediction replay

See `prediction_replay/README.md` for the required public reference releases. Run `python replay_all.py --averitec-dev PATH_TO_DEV --factcheck-gt PATH_TO_GT` to include that replay. The package includes the six Table 7 cases and predictions for 425 AVeriTeC, 600 KG600, and 1,017 exact-match SSN cases. The official Qwen subset and supplemental replay are documented in `official_qwen_ssn/README.md`.

## Citation, license, contact

Citation metadata is in `CITATION.cff`. Source code is released under the MIT license; data, tables and documentation are released under CC BY 4.0 (see `LICENSE`). Upstream corpora are not redistributed and remain under their own licenses, including the MIT-licensed FactCheck package noted in `prediction_replay/FACTCHECK_LICENSE.txt` and the CC BY-NC 4.0 terms of the AVeriTeC reference data.

Questions about the artifacts: Zhehao Liang, College of Software, Jilin University — liangzh25@mails.jlu.edu.cn.
