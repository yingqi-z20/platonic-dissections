"""Membership in the new sufficient conditions. The input format is D200 I320 ..."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = {"D": "正十二面体", "I": "正二十面体"}


def power(k, a):
    q, rem = divmod(k, a)
    if rem or not q or q & (q - 1):
        return None
    return q.bit_length() - 1


def matches(p, k):
    assert p in NAMES and k > 0
    if k % 6 == 0:
        yield f"6 × {k // 6}", "保向", "proper/README.md"
    r = power(k, 20)
    if r is not None:
        yield f"20 × 2^{r}", "允许反射", f"gold/{p}20.md"
    r = power(k, 100)
    if p == "D" and r is not None and r >= 1:
        yield f"100 × 2^{r}", "允许反射", "gold/D五进位.md"


def baseline(p, k):
    """Unrestricted existence in the main 2026-12-27 table, for D and I."""
    return (
        120 % k == 0
        or k % 6 == 0
        or k % 15 == 0
        or k in (16, 32, 80, 160, 50 if p == "D" else 14)
    )


def beyond(p, cap):
    found = set()
    for k in (20, 200) if p == "D" else (20,):
        while k <= cap:
            if not baseline(p, k):
                found.add(k)
            k *= 2
    return sorted(found)


def check():
    assert __debug__
    for p in NAMES:
        expected = {
            k for k in range(1, 20001) if list(matches(p, k)) and not baseline(p, k)
        }
        assert beyond(p, 20000) == sorted(expected)
        for cap, numbers in ((120, (0, 0)), (1000, (5, 2)), (10**6, (25, 12))):
            a = beyond(p, cap)
            assert len(a) == numbers[p == "I"]
            for k in a:
                result = list(matches(p, k))
                assert len(result) == 1
                assert (ROOT / result[0][-1]).is_file()
        assert len(list(matches(p, 6 * 7**20))) == 1
        assert len(list(matches(p, 20 << 2000))) == 1
        assert len(list(matches(p, 200 << 2000))) == (p == "D")
        assert not list(matches(p, 100))
    print("OK: family membership and comparison with the 2026-12-27 D/I table")


def main():
    parser = argparse.ArgumentParser(
        description="仅查本目录的充分条件，允许一份不连通。"
    )
    parser.add_argument("items", nargs="*", help="例如 D200、I320 或 D42")
    parser.add_argument(
        "--upto", type=int, help="列出相对 12 月 27 日表新增的一般存在性份数"
    )
    parser.add_argument("--check", action="store_true")
    opt = parser.parse_args()
    if opt.check:
        check()
    if opt.upto is not None:
        if opt.upto < 1:
            parser.error("上限须为正数")
        for p in NAMES:
            numbers = beyond(p, opt.upto)
            print(f"{NAMES[p]}新增 {len(numbers)} 项", *numbers)
    for item in opt.items:
        m = re.fullmatch(r"([DI])([1-9][0-9]*)", item.upper())
        if not m:
            parser.error("编号须为 D 或 I 加正整数")
        p, value = m.groups()
        k = int(value)
        result = list(matches(p, k))
        if not result:
            print(p + value, "本目录的族没有覆盖，不能据此判断有无解")
        for family, orientation, path in result:
            print(p + value, family, orientation, "families29/" + path)
    if not opt.check and opt.upto is None and not opt.items:
        parser.print_help()


if __name__ == "__main__":
    main()
