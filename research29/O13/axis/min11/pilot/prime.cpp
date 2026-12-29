#include <algorithm>
#include <iostream>
using namespace std;
int n, m, id, x[16], a[16], b[16], r[16], t[16], d, e, hi[16], lo[16];
int limit = 1000;
int best, record[16][160];
int Count[160];
inline bool ok(int i, int j, int l, int c) {
  // coefficient of d plus coefficient of e-d; independent offsets in B, M, C.
  int s[2] = {c ? -2 : 0, c ? -2 : 1};
  int v[3] = {i, j, l};
  int low[2] = {}, pos[2] = {};
  for (int z = 0; z < 3; ++z) {
    int k = v[z], w = z == 2 ? -1 : 1;
    int type = t[k];
    if (!k)
      continue;
    if (type >= 2)
      s[0] += w;
    if (type >= 4)
      s[1] += w;
    if (type % 2 == 0)
      continue;
    int u = type == 3;
    if (z == 2) {
      if (k == i || k == j) {
        pos[u]--;
        continue;
      }
      low[u]--;
    } else
      pos[u]++;
  }
  if (d == e)
    return (s[0] + low[0] < 0 && s[0] + pos[0] > 0) ||
           (!low[0] && !pos[0] && !s[0]);
  int M = max(s[0] + pos[0], s[1] + pos[1]),
      N = min(s[0] + low[0], s[1] + low[1]);
  return (M > 0 && N < 0) || (!M && !N);
}
// When the first two indices coincide their angular exponent is w_l.
// For l=0 both signs have the same zero angle.
int terms(int i,int j,int l) {
    if (!j && !l) return 0;
    int q = r[i] * (a[j]*a[l]+b[j]*b[l]);
    if (i == j) {
        if (l==0) q -= r[i] / 2 * 2;
        else q -= a[i]/2*2*a[l] + b[i]/2*2*b[l];
    }
    return q;
}

int quality(int c) {
  int dst = (c ? x[e] + x[e] : x[d] - x[e]) + 13;
  int z = 0;
  int A[16][16] = {}, B[16][16] = {}, C[16][16] = {};
  for (int i = 1; i < n; ++i)
    for (int j = 0; j < n; ++j)
      for (int l = 0; l < n; ++l) {
        if ((x[i] + x[j] - x[l] - dst) % 13)
          continue;
        if (!ok(i, j, l, c))
          continue;
        int q = terms(i, j, l);
        z += q;
        A[i][j] = max(A[i][j], q);
        B[i][l] = max(B[i][l], q);
        C[j][l] = max(C[j][l], q);
      }
  for (auto T : {A, B, C}) {
    int y = 0;
    for (int i = 0; i < n; ++i)
      for (int j = 0; j < n; ++j)
        y += T[i][j];
    z = min(z, y);
  }
  return z - (1 - z % 2);
}
void step(int u) {
  if (u == n) {
    int val = quality(1);
    if (val < limit && val <= best)
      return;
    int other = quality(0);
    if (other < limit && other <= best)
      return;
    best = max(best, min(val, other));
    if (min(val, other) >= limit) {
      cout << id << " " << best << " " << val << " " << other << " " << d << " "
           << e << " ";
      for (int k = 0; k < n; k++)
        cout << t[k];
      cout << "\n";
    }
    return;
  }
  if (u == d || u == e)
    return step(u + 1);
  if (r[u] % 2 == 0) {
    t[u] = 1;
    step(u + 1);
    t[u] = 5;
    step(u + 1);
  }
  if (d != e) {
    t[u] = 3;
    step(u + 1);
  }
}
int main(int argc, char **argv) {
  if (argc > 1)
    limit = atoi(argv[1]);
  while (cin >> id >> m >> n) {
    int ct = 0;
    for (int i = 0; i < n; i++) {
      cin >> x[i] >> a[i] >> b[i];
      r[i] = a[i] + b[i];
      ct += r[i] % 2;
    }
    best = 0;
    for (d = 1; d < n; d++)
      if (r[d] % 2)
        for (e = 1; e < n; e++)
          if (r[e] % 2 && ((d == e) == (ct == 1))) {
            t[d] = 2;
            t[e] = 4;
            step(1);
          }
    Count[best]++;
    record[m][best]++;
  }
  for (int i = 0; i < 140; i++)
    if (Count[i]) {
      cerr << i << " " << Count[i];
      for (int j = 7; j <= 12; j++)
        cerr << " " << record[j][i];
      cerr << "\n";
    }
  return 0;
}
