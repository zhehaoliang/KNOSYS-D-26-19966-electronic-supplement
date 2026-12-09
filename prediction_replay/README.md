# Prediction replay from public release keys

The votes are derived binary model outputs (0 means Valid). Each external row contains a dataset key, configuration, and three ordered votes. AVeriTeC uses zero-based positions in the pinned dev.json because that release supplies no explicit claim ID. The mapping matches archived claim, claim date, and speaker to the public record. KG600 uses the native FactCheck DBpedia JSON key and matches the complete triple. FB15k-237 uses split and one-based line number, with exact head, relation, and tail matching and a unique match across splits. The provenance JSON gives source links and SHA-256 digests. Public FB15k-237 membership is distinct from the SSN construction reference.

- AVeriTeC has 425 common-complete cases and KG600 has 600. Their vote file has 16,400 case-by-configuration rows. The replay uses the fixed same-backbone SC3 error event at temperature 0.7. It regenerates classification accuracy, binary fixed-error AUROC with half-credit for ties, and fractional capture at 18% capacity. The code uses only Python's standard library and runs without network access.
- SSN has 1,017 uniquely matched public triples out of 1,800 evaluation cases. It contributes 10,170 case-by-arm rows. Public FB15k-237 membership does not supply the frozen SSN construction labels. The included subset cannot replay the full SSN estimates.
- Table 7 gives six readable cases, with the source key and exact archive rendering in TABLE7_PUBLIC_CASES.csv. The external votes file excludes claim text, source evidence, and provider journals. Neither prediction table contains dataset labels or resampling groups. The existing component packages cover their designated interval families.

Download the version identified in the provenance manifest, acquire FactCheck DBpedia data/gt.json, and pass the two local files to the script.

    python replay_public_votes.py --averitec-dev dev.json --factcheck-gt gt.json --out calculated.csv

Cite the AVeriTeC release and respect its CC BY-NC 4.0 terms when acquiring and using its reference data. FactCheck publishes its repository with an MIT notice. The included FactCheck notice identifies the upstream software and dataset repository.
