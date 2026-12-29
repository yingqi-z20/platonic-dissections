#pragma once
#include "panel.hpp"
namespace panel {
W conjugations[48][3][256];
W reflect[3][256];
void setup(int mode) {
  start(mode);
  for (int k = 0; k < 48; k++)
    for (int j = 0; j < 3; j++)
      for (int e = 1; e < 256; e++) {
        int i = j * 8 + top(e), t = to48[i], h = to24[pr[k][pr[t][inv[k]]]];
        assert(h >= 0);
        conjugations[k][j][e] = conjugations[k][j][e & (e - 1)] | mark(h);
        reflect[j][e] = reflect[j][e & (e - 1)] | mark(inv24[i]);
      }
}
W twist(W u, int k) { return transform(u, conjugations[k]); }
using Data = array<W, 6>;
Data swapBC(Data z) {
  swap(z[1], z[2]);
  swap(z[3], z[4]);
  z[5] = transform(z[5], reflect);
  return z;
}
int weight(Data x) {
  int n = 0;
  for (W a : x)
    n += pop(a);
  return n;
}
bool fits(Data x, Data y) {
  for (int i = 0; i < 6; i++)
    if (x[i] & ~y[i])
      return false;
  return true;
}
Data diff(const Patterns &p, const V &J) {
  Data out;
  int k = 0;
  for (int i = 0; i < 3; i++)
    out[k++] = R(L(p.diff[i][i], inv24[J[i]]), J[i]);
  for (int i = 0; i < 3; i++)
    for (int j = i + 1; j < 3; j++)
      out[k++] = R(L(p.diff[i][j], inv24[J[i]]), J[j]);
  return out;
}
Data twist(const Data &x, int k) {
  Data out;
  for (int i = 0; i < 6; i++)
    out[i] = twist(x[i], k);
  return out;
}
Tern twist(const Tern &x, int k) {
  Tern out;
  for (int i = 0; i < 3; i++)
    out[i] = twist(x[i], k);
  return out;
}
U lift(W m) {
  U x = 0;
  for (; m; m &= m - 1)
    x |= bit(to48[top(m)]);
  return x;
}
bool valid(const Data &z, const Tern &t) {
  int k = 0;
  for (int i = 0; i < 3; i++) {
    for (W m = t[i]; m; m &= m - 1)
      if (L(t[i], inv24[top(m)]) & z[k])
        return false;
    k++;
  }
  for (int i = 0; i < 3; i++)
    for (int j = i + 1; j < 3; j++) {
      for (W m = t[i]; m; m &= m - 1)
        if (L(t[j], inv24[top(m)]) & z[k])
          return false;
      k++;
    }
  return true;
}
struct Inventory {
  map<Data, Tern> tab;
  int total = 0;
  void add(Data z, Tern t, bool exchange) {
    total++;
    Data best = z;
    int k = 0, s = 0;
    for (int j = 0; j <= int(exchange); j++) {
      Data w = j ? swapBC(z) : z;
      for (int g = 0; g < 48; g++) {
        if (twist(w[0], g) > best[0])
          continue;
        Data cur = twist(w, g);
        if (cur < best) {
          best = cur;
          k = g;
          s = j;
        }
      }
    }
    if (s)
      swap(t[1], t[2]);
    t = twist(t, k);
    assert(valid(best, t));
    auto [it, add] = tab.emplace(best, t);
    if (!add && t < it->second)
      it->second = t;
  }
  void read() {
    W a, b, c;
    int n;
    while (cin >> a >> b >> c >> n) {
      assert(n > 0 && n <= 576);
      Patterns p(a, b, c);
      // Regenerate the full language and then apply the hull test again.
      for (int i = 0; i < 3; i++) {
        Tern t{};
        t[i] = 1;
        p.build(H ^ p.a[i].base, t, i);
      }
      assert(p.hull());
      p.stat();
      for (int j = 0; j < n; j++) {
        int s;
        cin >> s;
        assert(cin && s >= 0 && s < 576);
        V J{0, s / 24, s % 24};
        add(diff(p, J), Tern{a, R(b, J[1]), R(c, J[2])}, pop(b) == pop(c));
      }
    }
    assert(cin.eof());
  }
  void output() const {
    for (auto [d, t] : tab) {
      for (W v : t)
        cout << v << " ";
      for (W u : d)
        cout << u << " ";
      cout << weight(d) << "\n";
    }
  }
};
} // namespace panel
