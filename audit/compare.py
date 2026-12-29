"""Compare exact windows with local, optional checkouts listed in PRIOR-ART.md."""
import argparse
from collections import defaultdict
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = {
    "4454aa": ["proof/proof.tex", "proof/sector3.md", "proof/check8.py",
               "decagon/verify.py", "octagon/verify.py"],
    "dtq1997": ["README.zh-CN.md"],
    "brh": ["scripts/independent_verifier.py", "scripts/n5_brh_conditional_certificate.py"],
    "coxeter": ["src/tile_cover.py"],
}


def windows(path, size):
    text = re.sub(r"\s+", "", path.read_text(encoding="utf-8"))
    for i in range(len(text) - size + 1):
        yield text[i:i + size]


def numbered_text(path):
    chunks = []
    numbers = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        cleaned = re.sub(r"\s+", "", line)
        chunks.append(cleaned)
        numbers.extend([number] * len(cleaned))
    return "".join(chunks), numbers


def matching_runs(local, external, size):
    """Locate every maximal exact match of at least size non-whitespace characters."""
    a, lines_a = numbered_text(local)
    b, lines_b = numbered_text(external)
    starts = defaultdict(list)
    for j in range(len(b) - size + 1):
        starts[b[j:j+size]].append(j)
    for i in range(len(a) - size + 1):
        for j in starts.get(a[i:i+size], ()):
            if i and j and a[i-1] == b[j-1]:
                continue
            length = size
            while i+length < len(a) and j+length < len(b) and a[i+length] == b[j+length]:
                length += 1
            yield (length, lines_a[i], lines_a[i+length-1], lines_b[j], lines_b[j+length-1])


def compare(directory, code):
    size = 64 if code else 30
    suffixes = {".cpp", ".hpp", ".inc", ".py"} if code else {".md"}
    corpus = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in suffixes
              and p.relative_to(ROOT).parts[0] not in {".git", "demo", "docs", "audit"}
              and not any(q.startswith("tmp") for q in p.relative_to(ROOT).parts[:-1])
              and (p.parent != ROOT or p.name in {"verify.py", "lookup.py", "recheck.py",
                                                 "orientation.md", "问题清单.md"})]
    index = defaultdict(set)
    external = 0
    for name, files in REFERENCES.items():
        for filename in files:
            if filename.endswith(".py") != code:
                continue
            external += 1
            path = directory / name / filename
            for token in windows(path, size):
                index[token].add((name, filename))
    pairs = set()
    for path in sorted(corpus):
        for token in windows(path, size):
            for ref in index.get(token, ()):
                pairs.add((path.relative_to(ROOT).as_posix(), *ref))
    print(f"window {size}, {len(corpus)} local files, {external} reference files, {len(pairs)} pairs")
    for local, name, filename in sorted(pairs):
        runs = list(matching_runs(ROOT / local, directory / name / filename, size))
        assert runs
        for n, start, end, left, right in runs:
            print(f"{n} chars  {local}:{start}-{end}  {name}/{filename}:{left}-{right}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="parent of the four reference directories")
    args = parser.parse_args()
    compare(args.directory, False)
    compare(args.directory, True)
