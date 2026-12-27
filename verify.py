"""Offline regression checks for the archived runs. Python 3.12+."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXT = ROOT / "extension"


def verify_files(folder):
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")


def read_probe(row):
    # Recompute the label from the printed orientations, independently of trials().
    prompt = row["request"]["prompt"]
    a, b = [json.loads(line[2:]) for line in prompt.splitlines()[1:3]]
    k, v = map(int, re.search(r"At rank (\d+), could the reading (\d+)", prompt).groups())
    truth = all(any(p[k - 1] == v for p in group) for group in (a, b))
    answer = json.loads(row["response"]["response"])["answer"]
    assert type(answer) is int and answer in (0, 1)
    return (a, b), k, v, truth, answer


def reflection(model):
    def probes(prefix):
        path = EXT / f"{prefix}_{model}.jsonl"
        return [read_probe(json.loads(line)) for line in path.read_text().splitlines()]

    left, right = probes("paired"), probes("mirror")
    assert len(left) == len(right) == 28
    changes = 0
    for (rows, k, v, truth, x), (other, j, w, label, y) in zip(left, right):
        assert rows == other and (k, j) == (2, 6)
        assert v + w == rows[0][0][-1] and truth == label
        changes += x != y
    complete = 0
    for i in range(0, 28, 2):
        assert left[i][0] == left[i+1][0]
        assert left[i][3] and not left[i+1][3]
        complete += all(t == z for *_, t, z in left[i:i+2] + right[i:i+2])
    assert len({str(row[0]) for row in left}) == 14
    scores = [sum(t == z for *_, t, z in side) for side in (left, right)]
    result = (*scores, changes, complete)
    print(model, "rank 2, rank 6, changes, complete cases", result)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for folder in (ROOT, EXT):
        verify_files(folder)
    for folder, script in ((ROOT, "audit.py"), (EXT, "check.py"), (EXT, "binary.py")):
        subprocess.run([sys.executable, "-E", "-s", "-B", script], cwd=folder, check=True)
    assert reflection("llama3.2") == (21, 14, 17, 2)
    assert reflection("qwen2.5") == (14, 14, 0, 0)
    print("Both manifests, archived scorers and reflection checks passed.")
