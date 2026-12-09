# Official Qwen SSN replication

Run python replay_component_counts.py with NumPy 2.3 for the 54 adjusted comparisons per service and 72 direct interactions. The arrays contain ordinal relation-group counts in the original resampling order. Their columns are case count, Invalid count, Valid count, correctly Invalid, correctly Valid, fixed errors, warnings, and warned fixed errors.

The public vote table has 8,136 case-configuration rows for 1,017 exact-match SSN positions, of which 1,016 have all 24 votes. The incomplete position contains a question mark for its missing vote. The public-key table supports subset metrics using the released construction labels. The 1,799-case common-complete analysis uses the ordinal relation-count input rather than that subset.

Run python replay_supplemental.py to reconstruct the 80 arm-by-reference rows, the missing-case accuracy and capture sensitivity, and the historical and common-panel capacity crossovers. It also writes a public-subset metrics CSV. SUPPLEMENTAL_SUFFICIENT_COUNTS.json contains ID-free vote-pattern counts split by reference and the two named error events, plus the single missing case's anonymous vote profile. Capacity curves use the archived counts in ssn_evidence_addenda/.

The resource table reports token-based estimates and a timeout reservation. Raw provider journals, unreleased SSN cases, reference evidence and case-level flip witnesses are retained under the original access conditions. S6 radii and the observed paired-warning tables are supplied as results.
