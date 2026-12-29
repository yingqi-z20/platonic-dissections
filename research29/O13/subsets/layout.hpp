#pragma once
#include "../certificate/probe.hpp"
#include <ctime>
#include <fstream>
#include <unordered_set>
U small(U m) {
  U low = m;
  for (U w = m; w; w &= w - 1)
    low = min(low, right(m, inv[top(w)]));
  return low;
}
U leftshift(U m, int y) {
  U out = 0;
  for (; m; m &= m - 1)
    out |= bit(pr[y][top(m)]);
  return out;
}
U conjugate(U m, int y) { return right(leftshift(m, y), inv[y]); }
struct Layout : Block {
  U base, group = 0, all = 0, delta = 0;
  Layout(U m) : Block(m), base(m) {
    for (int h = 0; h < 48; h++) {
      if (slot[h] == m)
        group |= bit(h);
      bool unique = true;
      for (int g = 0; g < h; g++)
        if (slot[g] == slot[h]) {
          unique = false;
          break;
        }
      if (unique)
        all |= bit(h);
    }
  }
  bool solve(U covered) {
    if (covered == ALL)
      return true;
    int t = top(ALL ^ covered);
    for (U y = by[t] & all; y; y &= y - 1) {
      U s = slot[top(y)];
      if (!(s & covered) && solve(covered | s))
        return true;
    }
    return false;
  }
  U compute() {
    U d = 0;
    if (!solve(base))
      return 0;
    for (int h = 1; h < 48; h++)
      if (!(base & slot[h]) && !(d & bit(h)) && solve(base | slot[h])) {
        d |= bit(h) | bit(inv[h]);
      }
    return delta = d;
  }
  bool trans(int index) {
    U a = 0;
    for (U m = base; m; m &= m - 1)
      a |= bit(4 + G[top(m)][index]);
    return pop(a) == 6;
  }
};
