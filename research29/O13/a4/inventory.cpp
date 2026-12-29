#include "../certificate/probe.hpp"
#include <chrono>
#include <fstream>
#include <numeric>
U H;
vector<int> J;
struct Unitary {
  int cart[48];
  U p(U mask) const {
    U z = 0;
    for (; mask; mask &= mask - 1)
      z |= bit(cart[top(mask)]);
    return z;
  }
};
vector<Unitary> generate() {
  set<array<int, 48>> maps;
  vector<Unitary> X;
  for (int g = 0; g < 48; g++)
    for (int t : J) {
      array<int, 48> L{};
      Unitary r;
      for (int j : J) {
        r.cart[j] = L[j] = pr[pr[pr[t][inv[g]]][j]][g];
        assert(H & bit(L[j]));
      }
      if (maps.insert(L).second)
        X.push_back(r);
    }
  return X;
}
using Trans = vector<Unitary>;
Trans minimal(const Trans &X, U w) {
  Trans stabilizer;
  for (auto &s : X) {
    U y = s.p(w);
    if (y < w)
      return {};
    if (y == w)
      stabilizer.push_back(s);
  }
  return stabilizer;
}
int det(Seq s) {
  int a[3][3]{};
  for (U m : s)
    for (; m; m &= m - 1) {
      auto g = G[top(m)];
      for (int j = 0; j < 3; j++)
        a[j][abs(g[j]) - 1] += g[j] > 0 ? 1 : -1;
    }
  int t = 0;
  for (int j = 0; j < 3; j++)
    t += a[0][j] * (a[1][(j + 1) % 3] * a[2][(j + 2) % 3] -
                    a[1][(j + 2) % 3] * a[2][(j + 1) % 3]);
  return t;
}
struct State {
  int idx = 0;
  U slot[48]{}, by[48]{}, group[3]{};
  set<pair<int, int>> D;
  State(const Table &t) {
    for (int i = 0; i < 3; i++) {
      for (int h : J) {
        U m = t.b[i]->slot[h];
        bool hit = false;
        for (U j = group[i]; j; j &= j - 1)
          if (slot[top(j)] == m)
            hit = true;
        if (hit)
          continue;
        slot[idx] = m;
        group[i] |= bit(idx);
        for (U p = m; p; p &= p - 1)
          by[top(p)] |= bit(idx);
        ++idx;
      }
    }
    gen(H, 0);
  }
  void gen(U rem, U x) {
    if (!rem) {
      D.insert({pop(group[0] & x), pop(group[1] & x)});
      return;
    }
    for (U a = by[top(rem)]; a; a &= a - 1) {
      int j = top(a);
      if (!(slot[j] & ~rem))
        gen(rem ^ slot[j], x | bit(j));
    }
  }
  bool mean() {
    if (D.empty())
      return false;
    for (auto [x, y] : D) {
      int a = x * 13 - 12, b = y * 13 - 12;
      bool ok = false;
      for (auto [u, v] : D) {
        int c = u * 13 - 12, d = v * 13 - 12;
        int z = a * d - b * c;
        if (z < 0 || (z == 0 && a * c + b * d <= 0))
          ok = true;
      }
      if (!ok)
        return false;
    }
    return true;
  }
};
int main() {
  init();
  for (int h = 0; h < 48; h++) {
    auto g = G[h];
    if (g[0] * g[1] * g[2] > 0 && ((abs(g[0]) % 3) + 1 == abs(g[1]))) {
      J.push_back(h);
      H |= bit(h);
    }
  }
  assert(J.size() == 12);
  auto X = generate();
  assert(X.size() == 288);
  vector<U> E[13];
  for (U w = H; w; w = (w - 1) & H)
    E[pop(w)].push_back(w);
  for (int a = 5; a <= 11; a++)
    for (int b = 1; b <= a; b++) {
      int c = 13 - a - b;
      if (c <= 0 || c > b)
        continue;
      // Count necessary degrees before subset enumeration.
      vector<pair<int, int>> possible;
      for (int i = 0; i <= 12 / a; i++)
        for (int j = 0; j <= 12 / b; j++)
          if (a * i + b * j <= 12 && (12 - a * i - b * j) % c == 0)
            possible.emplace_back(i, j);
      bool valid = possible.size() > 1;
      for (auto [x, y] : possible) {
        int m = x * 13 - 12, n = y * 13 - 12;
        bool ok = false;
        for (auto [u, v] : possible) {
          int l = m * (13 * v - 12) - n * (13 * u - 12);
          if (l < 0 || (!l && m * (13 * u - 12) + n * (13 * v - 12) <= 0))
            ok = true;
        }
        if (!ok)
          valid = false;
      }
      if (!valid)
        continue;
      int num = 0, ns = 0, np = 0;
      for (U A : E[a]) {
        auto Y = minimal(X, A);
        if (Y.empty())
          continue;
        for (U B : E[b]) {
          auto Z = minimal(Y, B);
          if (Z.empty())
            continue;
          for (U C : E[c]) {
            if (minimal(Z, C).empty())
              continue;
            ++num;
            Seq s{A, B, C};
            if (det(s))
              continue;
            ++ns;
            State st{Table(s)};
            if (!st.mean())
              continue;
            ++np;
            cout << a << " " << b << " " << c << " " << A << " " << B << " "
                 << C;
            for (auto [i, j] : st.D)
              cout << " " << i << "," << j;
            cout << "\n";
          }
        }
      }
      cerr << a << "+" << b << "+" << c << " " << num << " " << ns << " " << np
           << " " << double(clock()) / CLOCKS_PER_SEC << endl;
    }
}
