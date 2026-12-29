#pragma once
#include "../subsets/table.hpp"
#include <ctime>
namespace panel {
using namespace work;
using Tern = array<W, 3>;
struct Small {
  int x, y;
  Small(Tern u) : x(13 * pop(u[0]) - 24), y(13 * pop(u[1]) - 24) {}
};
bool standard(W m) {
  for (int l = 1; l < 24; l++)
    if (normalize(L(m, l)) < m)
      return false;
  return true;
}
struct Sharp : Piece {
  W alts[24]{};
  Sharp(W m) : Piece(m) {
    for (int i = 0; i < 24; i++)
      alts[slot[i]] |= mark(i);
  }
  W exact(W goal) const {
    W x = by[top(goal)] & all;
    for (; x; x &= x - 1)
      if (mask[top(x)] == goal)
        return mark(top(x));
    return 0;
  }
};
struct Patterns {
  Sharp a[3];
  // Each slot in an orbit may use any one of its actual labels.
  vector<Tern> words;
  int count[3]{};
  W diff[3][3]{}, primary[3]{H, H, H};
  W stab[3]{H, H, H};
  Patterns(W x, W y, W z) : a{x, y, z} {}
  void add(Tern u) { words.push_back(u); }
  void build(W rest, Tern u, int first = 0) {
    if (!rest) {
      add(u);
      return;
    }
    for (int i = first; i < 3; i++)
      for (W x = a[i].by[top(rest)] & a[i].all; x; x &= x - 1) {
        int j = top(x);
        W y = a[i].mask[j];
        if (!(rest & y) || (y & ~rest))
          continue;
        u[i] |= mark(j);
        build(rest ^ y, u, first);
        u[i] ^= mark(j);
      }
  }
  bool hull() {
    vector<Small> v;
    for (Tern u : words)
      v.emplace_back(u);
    if (v.empty())
      return false;
    // Inner face through the mean.
    vector<bool> ok(v.size(), true);
    for (auto p : v) {
      int side = 0;
      for (auto q : v) {
        int d = p.x * q.y - p.y * q.x;
        if (d)
          side |= d > 0 ? 1 : 2;
      }
      if (side != 3) {
        bool rev = false;
        for (int j = 0; j < (int)v.size(); j++) {
          auto q = v[j];
          if (p.x * q.y != p.y * q.x)
            ok[j] = false;
          else if (p.x * q.x + p.y * q.y < 0)
            rev = true;
        }
        if (!rev)
          return false;
      }
    }
    int n = 0;
    for (int j = 0; j < (int)v.size(); j++)
      if (ok[j])
        words[n++] = words[j];
    words.resize(n);
    return n;
  }
  void stat() {
    for (auto u : words) {
      W slots[3]{};
      for (int i = 0; i < 3; i++) {
        for (W x = u[i]; x; x &= x - 1)
          slots[i] |= a[i].alts[top(x)];
        count[i] += pop(u[i]);
        if (u[i]) {
          if (pop(slots[i]) != pop(u[i])) {
            stab[i] = 1;
            primary[i] = 1;
          } else {
            for (W h = stab[i] & ~1u; h; h &= h - 1)
              if (L(u[i], top(h)) != u[i])
                stab[i] ^= mark(top(h));
            for (W x = u[i]; x; x &= x - 1)
              primary[i] &= R(u[i], inv24[top(x)]);
          }
        }
      }
      for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
          for (W z = u[j]; z; z &= z - 1) {
            W avail = slots[i];
            if (i == j)
              avail ^= a[j].alts[top(z)];
            for (W w = a[j].alts[top(z)]; w; w &= w - 1)
              diff[i][j] |= R(avail, inv24[top(w)]);
          }
    }
    for (int j = 0; j < 3; j++)
      assert(count[j] && !(diff[j][j] & 1) && primary[j] == stab[j]);
  }
};
struct Filler {
  Sharp a;
  map<W, vector<array<W, 2>>> gaps;
  Filler(W m) : a(m) {}
  void rec(W rest, int k, W after, W x) {
    if (!k) {
      gaps[normalize(rest)].push_back({x, rest});
      return;
    }
    for (; after; after &= after - 1) {
      W m = mark(top(after)), u = a.mask[top(m)];
      if (!(u & ~rest))
        rec(rest ^ u, k - 1, after ^ m, x | m);
    }
  }
  void fixed(int k) { rec(H ^ a.base, k - 1, a.all & ~1u, 1); }
};
} // namespace panel
