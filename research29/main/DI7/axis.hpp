#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

using Bits = __uint128_t;
constexpr Bits all = (Bits(1) << 120) - 1;
inline Bits bit(int i) { return Bits(1) << i; }
inline int first(Bits u) {
  return uint64_t(u) ? __builtin_ctzll(uint64_t(u))
                     : 64 + __builtin_ctzll(uint64_t(u >> 64));
}
int perm[120][62], mul[120][120], inv[120];
long long cnt[6];
void hit(int j) { ++cnt[j]; }
void init() {
  ifstream f("group.dat");
  for (auto &u : perm)
    for (int &x : u)
      f >> x;
  for (auto &u : mul)
    for (int &x : u)
      f >> x;
  assert(f);
  for (int i = 0; i < 120; i++) {
    inv[i] = find(mul[i], mul[i] + 120, 0) - mul[i];
    assert(inv[i] < 120 && mul[i][119] == 119 - i);
  }
}
struct Set7 {
  int a[7] = {}, n = 0;
  int operator[](int i) const { return a[i]; }
  void put(int v) {
    assert(n < 7);
    a[n++] = v;
  }
  void pop() {
    assert(n);
    --n;
  }
  int *begin() { return a; }
  int *end() { return a + n; }
  const int *begin() const { return a; }
  const int *end() const { return a + n; }
};
ostream &operator<<(ostream &o, const Set7 &S) {
  for (int i = 0; i < S.n; i++)
    o << (i ? "," : "") << S[i];
  return o;
}
Set7 parse(string u) {
  replace(u.begin(), u.end(), ',', ' ');
  istringstream f(u);
  Set7 a;
  int x;
  while (f >> x)
    a.put(x);
  return a;
}
