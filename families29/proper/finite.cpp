// Small-parameter check. C++17, unsigned 128-bit intermediates.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

using I = std::uint64_t;
using V = std::vector<I>;
static I p;
I add(I a, I b) { return a + b >= p ? a + b - p : a + b; }
I sub(I a, I b) { return a >= b ? a - b : a + p - b; }
I mul(I a, I b) { return (I)((__uint128_t)a * b % p); }
I power(I a, I k) {
  I u = 1;
  for (; k; k /= 2, a = mul(a, a))
    if (k % 2)
      u = mul(u, a);
  return u;
}
void need(bool f) {
  if (!f)
    throw std::runtime_error("check failed");
}
int main() {
  int n;
  while (std::cin >> n) {
    need(n >= 7 && n <= 20000 && n % 2 && n % 5);
    int r = n / 2;
    V z(n + 1), h(n), inv(n), f(n);
    p = 110000000000000000ULL / n * n + 1;
    for (;; p += 2 * n) {
      need(p < 1000000000000000000ULL);
      if (p % 2 == 0) {
        p += n;
        continue;
      }
      z[1] = power(2, (p - 1) / n);
      if (z[1] == 1 || power(z[1], n) != 1)
        continue;
      z[0] = 1;
      for (int i = 2; i <= n; i++)
        z[i] = mul(z[i - 1], z[1]);
      bool ok = z[n] == 1;
      for (int i = 1; i < n; i++)
        ok = ok && std::gcd(z[i] - 1, p) == 1;
      if (!ok)
        continue;
      for (int i = 0; i < n; i++) {
        h[i] = add(z[i], z[n - i]);
        inv[i] = power(add(1, z[i]), p - 2);
        ok = ok && mul(inv[i], add(1, z[i])) == 1;
      }
      if (ok)
        break;
    }
    // h_i+h_j = z^(-i) (1+z^(i-j))(1+z^(i+j)).
    auto H = [&](int i, int j) {
      return mul(z[i], mul(inv[(i - j + n) % n], inv[(i + j) % n]));
    };
    int trial = 0;
    for (;; trial++) {
      need(trial < 200);
      I state = trial * 192837613ULL + n;
      std::vector<int> a;
      for (int k = 2; k <= r; k++) {
        state = state * 6364136223846793005ULL + 1442695040888963407ULL;
        bool neg = trial == 0 ? false : trial == 1 ? k == 2 : state >> 63;
        a.push_back(neg ? n - k : k);
      }
      bool ok = true;
      for (int i = 1; i < n; i++) {
        f[i] = 0;
        for (int k : a) {
          int w = i * k % n;
          f[i] = add(f[i], sub(z[w], z[n - w]));
        }
        if (!f[i])
          ok = false;
      }
      if (!ok)
        continue;
      // Normalize the first exponent by Galois action. Check all nonzero
      // intersections except reciprocal cube roots paired with equal cube
      // roots.
      std::unordered_map<I, bool> tbl;
      for (int i = 1; i < n; i++)
        if (n % i == 0)
          for (int j = 1; j < n; j++) {
            I u = mul(sub(f[i], f[j]), H(i, j));
            if (!u) {
              if (i != j)
                ok = false;
              continue;
            }
            tbl[u] = tbl[u] || !(3 * i == n && i + j == n);
          }
      for (int i = 1; i < n && ok; i++)
        for (int j = i; j < n; j++) {
          I v = mul(add(mul(h[j], f[i]), mul(h[i], f[j])), H(i, j));
          if (!v) {
            if (i + j != n)
              ok = false;
            continue;
          }
          auto it = tbl.find(v);
          if (it != tbl.end() && (it->second || !(i == j && 3 * i % n == 0))) {
            ok = false;
            break;
          }
        }
      if (ok)
        break;
      if (n <= 100) {
        // Direct directed triangle test, no assumptions on accidental
        // equalities.
        std::unordered_map<I, std::unordered_set<I>> out;
        for (int i = 1; i < n; i++)
          for (int j = 1; j < n; j++) {
            I u = mul(sub(f[i], f[j]), H(i, j));
            I v = mul(add(mul(h[j], f[i]), mul(h[i], f[j])), H(i, j));
            out[v].insert(u);
          }
        bool cycle = false;
        for (const auto &s : out)
          for (I t : s.second)
            if (out.count(t)) {
              for (I w : out.at(t))
                if (out.count(w) && out.at(w).count(s.first))
                  cycle = true;
            }
        if (!cycle)
          break;
      }
    }
    std::cout << n << " " << p << " " << z[1] << " " << trial << std::endl;
  }
}
