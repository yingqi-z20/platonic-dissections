#include "axis.hpp"
using Fill = array<int, 7>;
using Vec = vector<int>;
int d, stepN;
struct Builder {
  int c[7], ord[7], kind[7];
  Vec fiber[7];
  Vec req[7];
  Bits permitted = 0;

  Set7 A, B;
  Vec stab, H;

  int nrow[120];
  Bits rows[120][8];
  bool local(Bits left) {
    if (!left)
      return true;
    int best = 8, h = -1;
    for (Bits u = left; u; u &= u - 1) {
      int v = first(u);
      int n = 0;
      for (int i = 0; i < nrow[v] && n < best; ++i)
        n += !(rows[v][i] & ~left);
      if (!n)
        return false;
      if (n < best) {
        h = v;
        best = n;
        if (n == 1)
          break;
      }
    }
    for (int i = 0; i < nrow[h]; i++)
      if (!(rows[h][i] & ~left) && local(left ^ rows[h][i]))
        return true;
    return false;
  }
  bool ok(const Set7 &A, const Set7 &B) {
    fill_n(nrow, 120, 0);
    for (Bits u = permitted; u; u &= u - 1) {
      int g = first(u);
      for (auto &t : {A, B}) {
        Bits m = 0;
        for (int a : t)
          m |= bit(mul[a][g]);
        for (int a : t) {
          int x = mul[a][g];
          rows[x][nrow[x]++] = m;
        }
      }
    }
    return local(all);
  }
  set<Fill> seen[4];
  void success() {
    hit(1);
    if (!ok(A, B))
      return;
    hit(2);
    Set7 X = A;
    sort(X.begin(), X.end());
    auto norm = [&](Set7 K, Set7 J) {
      sort(K.begin(), K.end());
      sort(J.begin(), J.end());
      Fill u{};
      copy(K.begin(), K.end(), u.begin());
      copy(J.begin(), J.end(), u.begin() + K.n);
      return u;
    };
    for (int r : H) {
      Set7 Y;
      for (int b : B)
        Y.put(mul[b][r]);
      auto u = norm(X, Y);
      if (!seen[B.n].insert(u).second)
        continue;
      hit(3);
      // Exhaust all choices that minimize the first entry, and hence attain the
      // minimum pair in the product of the stabilizer of c and H
      Fill best = u;
      for (int l : stab) {
        int v = 120;
        for (int a : X) {
          int z = perm[mul[l][a]][d];
          for (int j = 0; j < 7; j++)
            if (c[j] == z)
              v = min(v, fiber[j][0]);
        }
        if (v > best[0])
          continue;
        for (int a : X) {
          int w = mul[inv[mul[l][a]]][v];
          if (perm[w][d] != d)
            continue;
          Set7 P, Q;
          for (int b : X)
            P.put(mul[l][mul[b][w]]);
          for (int b : Y)
            Q.put(mul[l][mul[b][w]]);
          auto g = norm(P, Q);
          if (g < best)
            best = g;
        }
      }
      if (u != best && !seen[B.n].insert(best).second)
        continue;
      hit(4);
      Set7 K, J;
      for (int i = 0; i < 7; i++)
        if (i < X.n)
          K.put(best[i]);
        else
          J.put(119 - best[i]);
      cout << K << " " << J << "\n";
    }
  }
  // A slot hit at just one entry forces an entire source coset choice.
  void assign(int i, Bits reqA, Bits reqB) {
    if (i == 7) {
      success();
      return;
    }
    int pos = ord[i], color = kind[pos];
    Set7 &t = color ? B : A;
    for (int g : fiber[pos]) {
      if (find(t.begin(), t.end(), g) != t.end())
        continue;
      t.put(g);
      Bits a = reqA, b = reqB;
      for (int y : req[pos])
        (color ? b : a) |= bit(mul[inv[g]][y]);
      Bits used = 0;
      bool good = true;
      for (int j = 0; j < 2 && good; j++)
        for (Bits z = j ? b : a; z; z &= z - 1) {
          int u = first(z);
          for (int v : j ? B : A) {
            Bits w = bit(mul[v][u]);
            if (w & used) {
              good = false;
              break;
            }
            used |= w;
          }
          if (!good)
            break;
        }
      if (good)
        assign(i + 1, a, b);
      t.pop();
      // Only for the first entry in each list. All relative twists are
      // restored.
      if (!t.n)
        break;
    }
  }
  void run(const Vec &W) {
    for (auto &s : seen)
      s.clear();
    for (int i = 0; i < 7; i++) {
      fiber[i].clear();
      req[i].clear();
      for (int g = 0; g < 120; g++)
        if (perm[g][d] == c[i])
          fiber[i].push_back(g);
    }
    for (int s = 0; s < 120; s++) {
      int n = 0, j = -1;
      for (int i = 0; i < 7; i++)
        for (int v : W)
          if (perm[s][v] == c[i]) {
            n++;
            j = i;
          }
      assert(n);
      if (n == 1)
        req[j].push_back(s);
    }
    stab.clear();
    H.clear();
    Vec C(c, c + 7);
    sort(C.begin(), C.end());
    for (int g = 0; g < 120; g++) {
      if (perm[g][d] == d)
        H.push_back(g);
      Vec T;
      for (int a : C)
        T.push_back(perm[g][a]);
      sort(T.begin(), T.end());
      if (T == C)
        stab.push_back(g);
    }
    assert(stab.size() && int(H.size()) == 120 / stepN);
    for (int i = 1; i < 128; i++) {
      if (__builtin_popcount(i) > 3)
        continue;
      hit(0);
      for (int j = 0; j < 7; j++) {
        ord[j] = j;
        kind[j] = i >> j & 1;
      }
      sort(ord, ord + 7, [&](int j, int k) {
        return kind[j] != kind[k] ? kind[j] < kind[k]
                                  : req[j].size() > req[k].size();
      });
      assign(0, 0, 0);
    }
  }
} bld;
int main(int argc, char **argv) {
  assert(argc == 2);
  init();
  ifstream f(argv[1]);
  int n;
  f >> d >> n;
  stepN = d == 0 ? 12 : d == 12 ? 20 : 30;
  Vec W(n);
  for (int &v : W)
    f >> v;
  for (int g = 0; g < 120; g++)
    if (find(W.begin(), W.end(), perm[inv[g]][d]) != W.end())
      bld.permitted |= bit(g);
  assert(bld.permitted);
  int m = 0;
  while (f >> bld.c[0]) {
    for (int j = 1; j < 7; j++)
      f >> bld.c[j];

    assert(f);
    bld.run(W);
    m++;
  }
  cerr << m << " ";
  for (int i = 0; i < 5; i++)
    cerr << cnt[i] << " ";
  cerr << endl;
}
