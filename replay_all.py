"""Verify the archive and run the supplied offline aggregate replays."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import argparse
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RECALCULATE = ("replay.py", "--check", "--out", "recalculated")
CHECKS = {
    "Aggregate_Replay.zip": [("self_test.py",), RECALCULATE],
    "HCOMP_Aggregate_Point_Replay.zip": [("replay.py",)],
    "HCOMP_Four_Family_Recovery_Aggregate_Replay.zip": [("replay.py",)],
    "HCOMP_Prompt_Position_Tables.zip": [],
    "R2_05_Four_Family_Aggregate_Replay.zip": [RECALCULATE],
    "R2_07_Aggregate_Diagnostics.zip": [],
    "Temperature_Factorial_Aggregate_Replay.zip": [RECALCULATE],
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--averitec-dev", type=Path)
    parser.add_argument("--factcheck-gt", type=Path)
    args = parser.parse_args()
    if (args.averitec_dev is None) != (args.factcheck_gt is None):
        parser.error("Provide both public reference files together.")
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Hash mismatch: {name}")
    sys.path.insert(0, str(ROOT / "protocol"))
    from r3_label_parser import parse_json_label
    from v2_protocol import parse
    assert parse_json_label('{"label":"Valid"}', "stop") == "Valid"
    assert parse_json_label('{"label":"Valid","label":"Invalid"}', "stop") == "ERROR"
    assert parse_json_label('{"label":"Valid"}', "length") == "ERROR"
    assert parse('{"p_valid":0.5}')["vote_invalid"] == 0
    for name, commands in CHECKS.items():
        print(f"\n{name}", flush=True)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder).resolve()
            with ZipFile(ROOT / "aggregate_replay" / name) as archive:
                for file in archive.namelist():
                    if not (target / file).resolve().is_relative_to(target):
                        raise ValueError(f"Unsafe archive member: {file}")
                if archive.testzip() is not None:
                    raise ValueError(f"Corrupt archive: {name}")
                archive.extractall(target)
            for command in commands:
                subprocess.run([sys.executable, "-B", *command], cwd=target, check=True)
            if not commands:
                print("Verified archive. Contents are reference tables.")
    current = ROOT / "official_qwen_ssn"
    for script in ("replay_component_counts.py", "replay_supplemental.py"):
        subprocess.run([sys.executable, "-B", script], cwd=current, check=True)
    if args.averitec_dev is not None:
        external = ROOT / "prediction_replay"
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "external.csv"
            subprocess.run([sys.executable, "-B", str(external/"replay_public_votes.py"),
                "--averitec-dev", str(args.averitec_dev.resolve()),
                "--factcheck-gt", str(args.factcheck_gt.resolve()), "--out", str(output)], check=True)
            import csv
            with output.open(encoding="utf8",newline="") as f:
                got=list(csv.DictReader(f))
            with (external/"EXTERNAL_ARM_METRICS_REPLAY.csv").open(encoding="utf-8-sig",newline="") as f:
                want=list(csv.DictReader(f))
            key=lambda r:tuple(r[k] for k in ("dataset","backbone","temperature","method"))
            columns=("n","fixed_errors","K","accuracy","fixed_auroc","fixed_capture")
            want={key(r):r for r in want}
            assert len(got)==len(want)==32
            for r in got:
                expected=want.pop(key(r))
                assert all(abs(float(r[k])-float(expected[k]))<=1e-12 for k in columns)
            assert not want
            print("Verified all 32 public-key external arm summaries.")
    else:
        print("Public AVeriTeC/KG600 replay requires the two pinned source releases listed in prediction_replay/README.md.")
    print("\nAll requested checks passed.")

if __name__ == "__main__":
    main()
