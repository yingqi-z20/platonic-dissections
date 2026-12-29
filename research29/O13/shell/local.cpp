#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int ALL = 4095;
int P[12][12], T[12][6], mul[12][4096];
int a[6], active[30][6], ban[6][6], forbid[6][6][12], used[6], freeg[6],
    missing[6], cl[12];

long long calls, nodes, gaps, found;
vector<pair<int, int>> board[30];
int change(int X, int g) { return mul[g][X]; }
int countbits(int x) { return __builtin_popcount(x); }
int lsb(int x) { return __builtin_ctz(x); }
bool possible(int need, int elig) {
  if (!need)
    return true;
  int bit = need & -need;
  for (int j = elig; j; j &= j - 1) {
    int h = lsb(j), v = cl[h];
    if ((v & bit) && !(v & ~need) && possible(need ^ v, elig ^ (1 << h)))
      return true;
  }
  return false;
}
bool finish() {
  gaps++;
  for (int h = 0; h < 12; h++) {
    cl[h] = 0;
    for (int Y = used[T[h][0]]; Y; Y &= Y - 1)
      cl[h] |= 1 << P[lsb(Y)][h];
  }
  for (int t = 5; t < 14; t++) {
    int covered = 0;
    for (int c = 0; c < 6; c++)
      for (int Y = used[c]; Y; Y &= Y - 1)
        covered |= change(active[t][c], lsb(Y));
    if (!possible(ALL ^ covered, ALL))
      return false;
  }
  return true;
}
void extend() {
  nodes++;
  int i = -1, b = 100;
  for (int j = 0; j < 6; j++)
    if (missing[j]) {
      int p = countbits(freeg[j]) - missing[j];
      if (p < 0)
        return;
      if (p < b) {
        b = p;
        i = j;
      }
    }
  if (i == -1) {
    if (finish()) {
      if (true) {
        cerr << "ex";
        for (int x : used)
          cerr << ' ' << x;
        cerr << endl;
      }
      found++;
    }
    return;
  }
  int saved[6];
  copy(freeg, freeg + 6, saved);
  int pool = freeg[i];
  while (countbits(pool) >= missing[i]) {
    int g = lsb(pool);
    pool &= pool - 1;
    used[i] |= 1 << g;
    missing[i]--;
    for (int j = 0; j < 6; j++)
      freeg[j] = (i == j ? pool : saved[j]) & ~forbid[i][j][g];
    extend();
    used[i] ^= 1 << g;
    missing[i]++;
  }
  copy(saved, saved + 6, freeg);
}
void run(const int *X) {
  calls++;
  for (int t = 0; t < 30; t++) {
    fill(active[t], active[t] + 6, 0);
    auto add = [&](int i, int d) {
      for (int z = X[i]; z; z &= z - 1) {
        int h = lsb(z), c = T[h][d];
        assert(!(active[t][c] >> h & 1));
        active[t][c] |= 1 << h;
      }
    };
    if (t < 5)
      add(t, 0);
    for (auto [i, d] : board[t])
      if (i < 5)
        add(i, d);
    int n = 0;
    for (int i = 0; i < 6; i++)
      n += a[i] * countbits(active[t][i]);
    assert(n <= 12 && (t >= 5 || n == 12));
  }
  for (int i = 0; i < 6; i++)
    if (a[i])
      for (int j = 0; j < 6; j++)
        if (a[j]) {
          int m = 0;
          for (int t = 0; t < 30; t++) {
            int x = active[t][i], y = active[t][j];
            if (!x || !y)
              continue;
            for (int g = 0; g < 12; g++)
              if (x & change(y, g))
                m |= 1 << g;
          }
          ban[i][j] = m;
          for (int g = 0; g < 12; g++)
            forbid[i][j][g] = change(m, g);
        }
  for (int j = 0; j < 6; j++) {
    if (!a[j]) {
      freeg[j] = used[j] = missing[j] = 0;
      continue;
    }
    used[j] = (j == 0);
    missing[j] = a[j] - (j == 0);
    freeg[j] = ALL ^ ban[0][j];
  }
  extend();
}
int main() {
  ios::sync_with_stdio(false);
  for (auto &r : P)
    for (int &x : r)
      cin >> x;
  for (auto &r : T)
    for (int &x : r)
      cin >> x;
  for (auto &row : board) {
    int n;
    cin >> n;
    for (int i = 0; i < n; i++) {
      int u, d;
      cin >> u >> d;
      row.emplace_back(u, d);
    }
  }
  for (int g = 0; g < 12; g++)
    for (int x = 1; x <= ALL; x++)
      mul[g][x] = mul[g][x & (x - 1)] | (1 << P[g][lsb(x)]);
  int n;
  cin >> n;
  assert(n > 0);
  for (int i = 0; i < n; i++) {
    calls = nodes = gaps = found = 0;
    for (int &x : a)
      cin >> x;
    int X[5];
    while (cin >> X[0] && X[0] >= 0) {
      for (int j = 1; j < 5; j++)
        cin >> X[j];
      run(X);
    }
    assert(cin);
    for (int x : a)
      cout << x << ' ';
    cout << calls << ' ' << nodes << ' ' << gaps << ' ' << found << endl;
  }
}
