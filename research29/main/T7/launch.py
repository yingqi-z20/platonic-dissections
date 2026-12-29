"""Run a fresh finite orientation audit on disjoint arithmetic progressions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
import sys

PARTS = {24: 8, 60: 32}
JOBS = [(n, i, m) for n, m in PARTS.items() for i in range(m)]


def launch(out, exe, workers, *, progress=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    exe = str(Path(exe).resolve())

    def work(job):
        n, i, m = job
        name = out / f"{n}-{i:03}"
        with name.with_suffix(".out").open("w") as f, name.with_suffix(".err").open("w") as e:
            ans = run([exe, str(n), str(i), str(m)], stdout=f, stderr=e)
        if progress:
            print(job, ans.returncode, flush=True)
        if ans.returncode not in (0, 1):
            raise RuntimeError(f"{job}: {ans.returncode}, see {name}.err")
        return ans.returncode

    with ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(work, JOBS))
    return max(results)


if __name__ == "__main__":
    sys.exit(launch(sys.argv[1], sys.argv[2], int(sys.argv[3]), progress=True))

