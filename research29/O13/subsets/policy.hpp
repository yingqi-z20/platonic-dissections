#pragma once
#include "probe.hpp"
using W = __uint128_t;
inline W column(int i) {
  assert(0 <= i && i < 128);
  return W(1) << i;
}
inline int first(W x) {
  assert(x);
  return U(x) ? top(U(x)) : 64 + top(U(x >> 64));
}
struct Choices : Block {
  U fresh = 0;
  int id[48]{}, n = 0;
  vector<U> states;
  struct Value {
    U may, must, some, every;
  };
  mutable vector<Value> cache;
  Choices(U m) : Block(m) {
    map<U, int> bins;
    for (int j = 0; j < 48; j++) {
      auto [it, added] = bins.emplace(slot[j], n);
      id[j] = it->second;
      if (added)
        n++, fresh |= bit(j);
    }
    gen(ALL, 0);
    assert(!states.empty());
    cache.resize(states.size() > 100 ? 4096 : states.size() > 1 ? 512 : 0);
  }
  void gen(U y, U r) {
    if (!y) {
      states.push_back(r);
      return;
    }
    for (U a = by[top(y)] & fresh; a; a &= a - 1) {
      int j = top(a);
      if (!(slot[j] & ~y))
        gen(y ^ slot[j], r | bit(id[j]));
    }
  }
  void query(U may, U must, U &some, U &every) const {
    some = 0;
    every = bit(n) - 1;
    if (states.size() == 1) {
      if (may == every)
        some = every;
      return;
    }
    if (!must && may == every) {
      some = may;
      every = 0;
      return;
    }
    U h = may * 0x9e3779b97f4a7c15ULL + must * 0x94d049bb133111ebULL;
    Value &v = cache[(h ^ (h >> 22) ^ (h >> 41)) & (cache.size() - 1)];
    if (v.may == may && v.must == must) {
      some = v.some;
      every = v.every;
      return;
    }
    for (U x : states)
      if (!(x & ~may) && !(must & ~x)) {
        some |= x;
        every &= x;
        if (some == may && every == must)
          break;
      }
    v = {may, must, some, every};
  }
};
struct Grammar {
  static const Choices *entry(U m) {
    static map<U, Choices> L;
    return &L.try_emplace(m, m).first->second;
  }
  const Choices *option[3];
  W full = 0;
  int start[3]{};
  W bits[3]{};
  W label(int i, int h) const { return column(start[i] + option[i]->id[h]); }
  W number(int code) const { return label(code / 48, code % 48); }
  Grammar(const Seq &S) {
    int n = 0;
    for (int i = 0; i < 3; i++) {
      option[i] = entry(S[i]);
      start[i] = n;
      n += option[i]->n;
      assert(n < 128);
      bits[i] = (column(n) - 1) ^ full;
      full |= bits[i];
    }
  }
  void query(W may, W must, W &some, W &every) const {
    some = 0;
    every = full;
    for (int i = 0; i < 3; i++) {
      if ((must & ~bits[i]) || !(may & bits[i]))
        continue;
      U a = 0, b = 0;
      option[i]->query(U((may & bits[i]) >> start[i]), U(must >> start[i]), a,
                       b);
      if (a) {
        some |= W(a) << start[i];
        every &= W(b) << start[i];
      }
    }
  }
};
