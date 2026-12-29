#pragma once
#include "probe.hpp"
#include <ctime>
#include <fstream>
#include <memory>
namespace singles {
struct Choice {
  U labels, occupied;
};
struct Cycle {
  U vertices = 0, flags = 0;
  vector<Choice> valid;
  bool select(U available, U required, U need, U forbidden, U &some, U &every,
              U &all, U &any, bool full) const {
    U a = 0, b = flags, c = 0, d = vertices;
    available &= flags;
    required &= flags;
    need &= vertices;
    forbidden &= vertices;
    bool ok = false;
    for (auto [x, y] : valid) {
      if ((x & ~available) || (required & ~x) || (need & ~y) || (forbidden & y))
        continue;
      if (!full)
        return true;
      a |= x;
      b &= x;
      c |= y;
      d &= y;
      ok = true;
    }
    some |= a;
    every |= b;
    all |= d;
    any |= c;
    return ok;
  }
};
struct Rings {
  U places[48]{};
  vector<Cycle> cycles;
  Rings(U b) {
    assert(pop(b) == 2);
    int g = top(b), h = top(b & (b - 1)), d = pr[h][inv[g]];
    for (U v = ALL; v; v &= v - 1) {
      int l = top(v);
      places[l] = right(b, l);
    }
    U seen = 0;
    while (seen != ALL) {
      Cycle &c = cycles.emplace_back();
      int s = top(ALL ^ seen);
      for (int i = s; !(c.vertices & bit(i)); i = pr[d][i]) {
        c.vertices |= bit(i);
        c.flags |= bit(pr[inv[g]][i]);
      }
      assert(!(seen & c.vertices));
      seen |= c.vertices;
      c.valid.push_back({0, 0});
      for (U x = c.flags; x; x = (x - 1) & c.flags) {
        U y = 0;
        for (U v = x; v; v &= v - 1)
          y |= places[top(v)];
        assert(!(y & ~c.vertices));
        if (pop(y) == 2 * pop(x))
          c.valid.push_back({x, y});
      }
    }
  }
  bool pack(U can, U must, U need, U forbid) const {
    U a = 0, b = 0, c = 0, d = 0;
    for (auto &t : cycles)
      if (!t.select(can, must, need, forbid, a, b, c, d, false))
        return false;
    return true;
  }
};
const Rings *rings(U b) {
  static map<U, Rings> memo;
  return &memo.try_emplace(b, b).first->second;
}
struct Duplex {
  const Rings *B;
  static constexpr int c = 0;
  vector<Choice> options;
  Duplex(Seq s) : B(rings(s[1])) {
    assert(s[2] == 1 && pop(s[0]) == 10);
    U w[48]{};
    options.reserve(50);
    options.push_back({0, 0});
    for (U p = ALL; p; p &= p - 1) {
      int h = top(p);
      w[h] = right(s[0], h);
      options.push_back({bit(h), w[h]});
      for (U q = ALL & (bit(h) - 1); q; q &= q - 1) {
        int j = top(q);
        if (!(w[j] & w[h]))
          options.push_back({bit(h) | bit(j), w[h] | w[j]});
      }
    }
    assert(options.size() >= 25);
  }
  bool possible(Seq can, Seq must) const {
    for (int i = 0; i < 3; i++)
      if (must[i] & ~can[i])
        return false;
    U occ = must[2];
    for (U x = must[1]; x; x &= x - 1) {
      U z = B->places[top(x)];
      if (z & occ)
        return false;
      occ |= z;
    }
    U gap = ALL & ~can[2];
    for (auto [x, w] : options) {
      if ((must[0] & ~x) || (x & ~can[0]) || (w & occ))
        continue;
      if (!(gap & ~(w | occ)))
        return true;
      if (B->pack(can[1], must[1], gap & ~w, w | must[2]))
        return true;
    }
    return false;
  }
  bool support(Seq &can, Seq &must, bool required) const {
    U hit = must[2];
    for (U x = must[1]; x; x &= x - 1) {
      U z = B->places[top(x)];
      if (z & hit)
        return false;
      hit |= z;
    }
    U gap = ALL & ~can[2];
    bool ok = false;
    Seq some{}, every{ALL, ALL, ALL};
    for (auto [x, w] : options) {
      if ((must[0] & ~x) || (x & ~can[0]) || (w & hit))
        continue;
      U a = 0, b = 0, c = 0, d = 0;
      bool works = true;
      for (auto &t : B->cycles)
        if (!t.select(can[1], must[1], gap & ~w, w | must[2], a, b, c, d,
                      true)) {
          works = false;
          break;
        }
      if (!works)
        continue;
      ok = true;
      some[0] |= x;
      some[1] |= a;
      some[2] |= ALL & ~(w | c);
      every[0] &= x;
      every[1] &= b;
      every[2] &= ALL & ~(w | d);
      if (some == can && every == must)
        return true;
    }
    if (!required && !must[0] && !hit)
      every = {};
    else if (!ok)
      return false;
    can = some;
    must = every;
    return true;
  }
};

} // namespace singles
