import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "certificate"))
from geometry import *


def initial():
    for S in groups():
        if len(S) == 8:
            yield bits(S)


if __name__ == "__main__":
    print(*initial())


def generate(letter):
    if letter == "e":
        for i, S in enumerate(alleq()):
            yield i, 0, 2 + i, S
    if letter == "a":
        for i, S in enumerate(alladj()):
            yield i, 2, 1, S
    if letter == "o":
        for i, S in enumerate(allopp()):
            yield i, -1, 1, S
    if letter == "l":
        for m in range(3):
            for i, S in enumerate(line(m)):
                yield 3 * m + i, 0, 0, S


if __name__ == "__main__":
    for letter in sys.argv[1:]:
        for i, ac, k, S in generate(letter):
            print(letter + str(i), ac, k, len(S), *(w for z in S for v in z for w in v))
