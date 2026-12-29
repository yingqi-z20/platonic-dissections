#pragma once
#include "../mixed/analytic.hpp"
#include "../mixed/difference.hpp"
#include <unordered_map>
namespace catalog {
using namespace panel;
struct Word {
  int i, j, k;
};
using Words = vector<Tern>;
Words fillPair(const Sharp &a, const Sharp &b, int index, int target) {
  Words out;
  auto rec = [&](auto &&rec, W rest, W x, W y) -> void {
    if (!rest) {
      Tern t{};
      t[index] = x;
      t[target] = y;
      out.push_back(t);
      return;
    }
    for (W r = a.all & a.by[top(rest)] & ~1u; r; r &= r - 1) {
      int g = top(r);
      W u = a.mask[g];
      if ((rest & u) == u)
        rec(rec, rest ^ u, x | mark(g), y);
    }
    for (W r = b.all & b.by[top(rest)]; r; r &= r - 1) {
      int g = top(r);
      W u = b.mask[g];
      if ((rest & u) == u)
        rec(rec, rest ^ u, x, y | mark(g));
    }
  };
  rec(rec, H ^ a.base, 1, 0);
  out.erase(
      remove_if(out.begin(), out.end(), [&](Tern t) { return !t[target]; }),
      out.end());
  return out;
}
struct Parts {
  vector<Sharp> X;
  vector<Words> P;
  Parts(int k, bool left) {
    long long count = 0, act = 0;
    for (W m : shapes(k)) {
      count += pop(Piece(m).all);
      if (left && !standard(m))
        continue;
      Sharp a(m);
      X.push_back(a);
      int i = k == 6 ? 0 : k == 4 ? 1 : 2;
      Tern u{};
      u[i] = 1;
      Words v;
      auto insert = [&](auto &&insert, W r) -> void {
        if (!r) {
          v.push_back(u);
          return;
        }
        for (W p = a.by[top(r)] & a.all; p; p &= p - 1) {
          int j = top(p);
          W y = a.mask[j];
          if (y & ~r)
            continue;
          u[i] ^= mark(j);
          insert(insert, r ^ y);
          u[i] ^= mark(j);
        }
      };
      insert(insert, H ^ m);
      P.push_back(std::move(v));
      act += !P.back().empty();
    }
    long long all = 1;
    for (int j = 1; j <= k; j++)
      all = all * (25 - j) / j;
    assert(count == all);
    cerr << "k " << k << " all " << all << " shapes " << X.size() << " pure "
         << act << endl;
  }
};
struct PairTable {
  vector<vector<Words>> list;
  PairTable(const Parts &U, const Parts &V, int i, int j) {
    long long count = 0, words = 0;
    for (auto &a : U.X) {
      auto &row = list.emplace_back();
      for (auto &b : V.X) {
        row.push_back(fillPair(a, b, i, j));
        words += row.back().size();
        count += !row.back().empty();
      }
    }
    cerr << "pair " << i << j << " " << count << " words " << words << " cpu "
         << double(clock()) / CLOCKS_PER_SEC << endl;
  }
};
struct Dictionary {
  Parts A{6, true}, B{4, false}, C{3, false};
  PairTable AB{A, B, 0, 1}, AC{A, C, 0, 2}, BC{B, C, 1, 2};
  using Marks = vector<pair<int, W>>;
  unordered_map<W, Marks> index;
  vector<vector<Words>> triples;
  Dictionary() {
    for (int i = 0; i < int(B.X.size()); i++) {
      const auto &b = B.X[i];
      auto rec = [&](auto &&rec, W after, W x, W u) -> void {
        if (pop(x) == 3) {
          index[u].emplace_back(i, x);
          return;
        }
        for (W r = after; r; r &= r - 1) {
          W v = b.mask[top(r)];
          if (u & v)
            continue;
          rec(rec, r & (r - 1), x | mark(top(r)), u | v);
        }
      };
      rec(rec, b.all, 0, 0);
    }
    cerr << "keys " << index.size() << " cpu "
         << double(clock()) / CLOCKS_PER_SEC << endl;
    triples.resize(B.X.size(), vector<Words>(C.X.size()));
  }
  void rebuild(int i) {
    for (auto &v : triples)
      for (auto &x : v)
        x.clear();
    // The single A label in a fully mixed partition can be right-normalized
    // to 1.
    W a = A.X[i].base;
    for (int k = 0; k < int(C.X.size()); k++) {
      const auto &c = C.X[k];
      for (W m = c.all; m; m &= m - 1) {
        W b = c.mask[top(m)];
        if (a & b)
          continue;
        for (W n = m & (m - 1); n; n &= n - 1) {
          W d = c.mask[top(n)];
          if ((a | b) & d)
            continue;
          auto it = index.find(H ^ (a | b | d));
          if (it != index.end())
            for (auto [j, x] : it->second)
              triples[j][k].push_back({1, x, mark(top(m)) | mark(top(n))});
        }
      }
    }
  }
  template <class Check> void each(int i, Check test) {
    rebuild(i);
    for (int j = 0; j < int(B.X.size()); j++)
      for (int k = 0; k < int(C.X.size()); k++) {
        const auto &u = A.P[i], &v = B.P[j], &w = C.P[k], &a = AB.list[i][j],
                   &b = AC.list[i][k], &c = BC.list[j][k], &d = triples[j][k];
        if (a.empty() && b.empty() && c.empty() && d.empty())
          continue;
        if (u.empty() && a.empty() && b.empty() && d.empty())
          continue;
        if (v.empty() && a.empty() && c.empty() && d.empty())
          continue;
        if (w.empty() && b.empty() && c.empty() && d.empty())
          continue;
        Patterns p(A.X[i].base, B.X[j].base, C.X[k].base);
        for (const auto *q : {&u, &v, &w, &a, &b, &c, &d})
          p.words.insert(p.words.end(), q->begin(), q->end());
        if (!p.hull())
          continue;
        test(p);
      }
  }
};
} // namespace catalog
