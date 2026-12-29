#pragma once
#define main preliminary
#include "edge.cpp"
#undef main
namespace post {
U parts[12], lefttab[48][6][256];
U stab = 0;
int send[4];
void launch() {
  setup();
  for (int g = 0; g < 48; g++) {
    parts[perm[inv[g]][4]] |= bit(g);
    for (int i = 0; i < 6; i++)
      for (int j = 1; j < 256; j++)
        lefttab[g][i][j] =
            lefttab[g][i][j & (j - 1)] | bit(pr[g][i * 8 + top(j)]);
  }
  stab = parts[4];
  for (U m : parts)
    assert(pop(m) == 4);
  for (int j = 0; j < 4; j++) {
    send[j] = -1;
    for (U h = K; h; h &= h - 1)
      if (perm[top(h)][0] == j)
        send[j] = top(h);
    assert(send[j] >= 0);
  }
}
U left(U x, int g) {
  U r = 0;
  for (int i = 0; i < 6; i++, x >>= 8)
    r |= lefttab[g][i][x & 255];
  return r;
}
bool minimum(U x) {
  for (U t = x; t; t &= t - 1)
    if (right(x, inv[top(t)]) < x)
      return false;
  return true;
}
struct BlockSet {
  U base, out;
};
vector<BlockSet> choices(const Face &v, int k, U X, bool first) {
  vector<BlockSet> cur{{0, 0}};
  U images[48];
  for (int g = 0; g < 48; g++)
    images[g] = left(X, g);
  for (int d = k; d < k + 4; d++) {
    if (!v[d])
      continue;
    vector<BlockSet> next;
    for (U t = parts[d]; t; t = (t - 1) & parts[d]) {
      if (pop(t) != v[d])
        continue;
      U m = 0;
      for (U x = t; x; x &= x - 1)
        m |= images[top(x)];
      if (pop(m) != v[d] * pop(X))
        continue;
      for (auto p : cur)
        if (!(p.out & m))
          next.push_back({p.base | t, p.out | m});
    }
    cur.swap(next);
  }
  if (first)
    cur.erase(remove_if(cur.begin(), cur.end(),
                        [](BlockSet a) {
                          for (U p = stab; p; p &= p - 1)
                            if (left(a.base, top(p)) < a.base)
                              return true;
                          return false;
                        }),
              cur.end());
  return cur;
}
struct Masked {
  U X, D;
  static U diffs(U x) {
    U m = 0;
    for (U t = x; t; t &= t - 1)
      m |= right(x, inv[top(t)]);
    return m ^ 1;
  }
  Masked(U x) : X(x), D(diffs(x)) {}
};
U diffs(U s) {
  U y = 0;
  for (U x = s; x; x &= x - 1)
    y |= left(s, inv[top(x)]);
  return y ^ 1;
}
int codebits(U z, U positions) {
  int x = 0;
  for (; positions; positions &= positions - 1)
    x = 2 * x + ((z >> top(positions)) & 1);
  return x;
}
int after(U a, U b) {
  return codebits(((ALL ^ a) & parts[opp[0]]) | (b & parts[0]),
                  parts[0] | parts[opp[0]]);
}
int before(U a, U b) {
  return codebits(((ALL ^ a) & parts[0]) | (b & parts[opp[0]]),
                  parts[0] | parts[opp[0]]);
}
struct Along {
  vector<Masked> states;
  Along(const vector<State> &L) {
    for (const auto &s : L)
      states.emplace_back(s.mask);
  }
  bool accepts(U a, U b, U a0, U b0) const {
    U conflict = diffs(a) | diffs(b);
    bool reached[256]{};
    vector<pair<int, int>> arcs;
    bool any = false;
    for (auto &x : states) {
      if (x.D & conflict)
        continue;
      U q = 0, r = 0;
      for (U z = x.X; z; z &= z - 1) {
        q |= right(a, top(z));
        r |= right(b, top(z));
      }
      int i = before(q, r), j = after(q, r);
      if (!j) {
        any = true;
        reached[i] = true;
      } else
        arcs.emplace_back(i, j);
    }
    if (!any)
      return false;
    for (;;) {
      bool done = true;
      for (auto [i, j] : arcs)
        if (!reached[i] && reached[j]) {
          reached[i] = true;
          done = false;
        }
      if (done)
        break;
    }
    if (!reached[0])
      return false;
    for (int i : send)
      if (!reached[after(right(a0, i), right(b0, i))])
        return false;
    return true;
  }
};
} // namespace post
