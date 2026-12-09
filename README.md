# Electronic supplement and aggregate replay

Extract the archive and run python replay_all.py with Python 3.11 or newer and NumPy 2.3. The runner verifies the manifest, runs the historical archives in separate temporary directories, and replays the official Qwen and DeepSeek comparisons from the shipped aggregate inputs.

- Historical aggregate arithmetic regenerates five CSVs, including 76 risk rows and 28 paired comparisons.
- Matched HCOMP arithmetic recalculates eight arm results and eight contrasts. Four-route arithmetic reproduces four CSVs, including leave-one-route-out predictions.
- HCOMP recovery recalculates 12 arm rows, 60 partitions, and 216 point differences. The prompt-position archive supplies complete exploratory summaries.
- The temperature checker recalculates 54 point contrasts and verifies 96 transition rows. The alternate-construction archive supplies reference tables and protocol templates.
- S57, S58, S59, and S93 display CSVs reproduce values at the printed precision. S75–S77 are full-precision aggregate records. Electronic table IDs preserve the archived numbering.

The protocol folder contains exact R3 templates, KG600 prompt documentation, the frozen R3 label parser, and the prospective support parser with its templates. Separate controlled component packages regenerate 232 HCOMP and 54 historical temperature interval results. The historical archives in this ZIP contain stored endpoints where indicated. The official SSN component package in this ZIP regenerates 108 within-service comparisons and 72 direct interactions, including intervals.

The three AVeriTeC cross-fit CSVs report archived aggregate metrics, paired contrasts and within-fold sensitivity. They contain no case identifiers or fold assignments.

## Public-key prediction replay

See prediction_replay/README.md for the required public reference releases. Run python replay_all.py --averitec-dev PATH_TO_DEV --factcheck-gt PATH_TO_GT to include that replay. The package includes the six Table 7 cases and predictions for 425 AVeriTeC, 600 KG600, and 1,017 exact-match SSN cases. The official Qwen subset and supplemental replay are documented in official_qwen_ssn/README.md.
