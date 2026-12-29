"""O13. Three arbitrary sets of the indicated sizes in each order-24 group."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from time import monotonic
from localize import D, prepare, build, unit, linechecks, mainchecks
from refine import rounds

expected = {
    "70": (1648, 3084, 4748, 2238, 1670),
    "71": (6544, 7860, 11232, 4140, 4261),
    "72": (88, 196, 381, 339, 386),
    "50": (10220, 10526, 24878, 10723, 8025),
    "51": (7572, 9308, 30479, 9451, 6655),
    "52": (4368, 4734, 9266, 2295, 1110),
}


def setup(tmp, ubsan=True):
    for src in ("trigger", "compact", "cover", "corner"):
        flags = ["-fsanitize=undefined", "-fno-sanitize-recover=all"] if ubsan else []
        run(
            ["c++", "-O3", "-std=c++17", *flags, D / (src + ".cpp"), "-o", tmp / src],
            check=True,
        )


def generate(tmp, mode, size):
    name = str(size) + str(mode)
    print("group", mode, "largest", size, flush=True)
    work = tmp / "shapes"
    with work.open("w") as f:
        run([tmp / "trigger", str(mode), str(size)], stdout=f, check=True)
    for i, key in enumerate(["compact", "cover"]):
        output = tmp / ("compact" + str(i))
        with work.open() as f, output.open("w") as h:
            run([tmp / key, str(mode)], stdin=f, stdout=h, check=True)
        work = output
    with work.open() as f:
        run([tmp / "corner", str(mode), tmp / ("cx" + name)], stdin=f, check=True)
    return "cx" + name


def validate(tmp, root, numbers):
    for branch, n in zip(("o", "a", "l0", "l1", "l2"), numbers, strict=True):
        name = root + branch
        file = tmp.parent / (name + ".in")
        assert len(file.read_text().splitlines()) == n
        check = mainchecks if branch in ("a", "o") else linechecks
        last = unit(tmp, root, branch, check)
        raw = last.read_text()
        if raw:
            assert name in ("cx70a", "cx72a")
            assert raw.split()[:2] == ["37", "2"]
            assert not rounds(
                tmp, name, raw, ["s", (3, 181, 290), (4, 160, 620), (4, 218, 2300)]
            )
    print("ALL EMPTY", root, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    start = monotonic()
    with TemporaryDirectory(dir=D) as td:
        tmp = Path(td)
        setup(tmp)
        place = tmp / "check"
        place.mkdir()
        prepare(place)
        for mode in [0, 1, 2]:
            build(place, mode)
            for size in [7, 5]:
                root = generate(tmp, mode, size)
                validate(place, root, expected[root[2:]])
                print("seconds", round(monotonic() - start, 3), flush=True)
        print("all six cases finished")
