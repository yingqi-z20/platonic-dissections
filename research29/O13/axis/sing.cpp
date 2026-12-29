#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
constexpr int M = 40;
int m, n, r, k, w[M][M], y[M], cnt[M], tot, odd[M], posi[M], neg[M], hi[M],
    lo[M];
bool taken[M];
int p0[M],q0[M]; long long nodes = 0;
void solve(int v) {
  ++nodes;
  int op = 0, need = 0, redo = 0;
  for (int a = 1; a <= m; a++) {
    int q = r - cnt[a];
    if (q > hi[v] || q < lo[v])
      return;
    op += (q & 1);
    if (q > 0)
      need += q;
    else
      redo -= q;
  }
  if (op > odd[v] || need > posi[v] || redo > neg[v])
    return;
  if (v == n) {
    ++tot;
    if (true) {
      cout << "Y";
      for (int j = 0; j < n; j++)
        cout << " " << y[j];
      cout << "\n";
    }
    return;
  }
  for (int i = 0; i < k; i++) {
    if (v <= 1 && i != v)
      continue;
    if (v>=2&&p0[v]==p0[v-1]&&q0[v]==q0[v-1]&&i<=y[v-1])continue; if(taken[i])
      continue;
    y[v] = i;
    taken[i] = true;
    for (int j = 0; j < v; j++) {
      int a = abs(i - y[j]);
      cnt[min(a, k - a)] += w[v][j];
    }
    solve(v + 1);
    for (int j = 0; j < v; j++) {
      int a = abs(i - y[j]);
      cnt[min(a, k - a)] -= w[v][j];
    }
    taken[i] = false;
  }
}
int main() {
  int id;
  while (cin >> k >> id >> n >> r) {
    int p[M], q[M];
    m = (k - 1) / 2;
    for (int i = 0; i < n; i++) {
      cin >> p[i] >> q[i];p0[i]=p[i];q0[i]=q[i];
      for (int j = 0; j < i; j++)
        w[i][j] = p[i] * p[j] - q[i] * q[j];
    }
    odd[n] = posi[n] = neg[n] = hi[n] = lo[n] = 0;
    for (int i = n - 1; i >= 0; i--) {
      odd[i] = odd[i + 1];
      posi[i] = posi[i + 1];
      neg[i] = neg[i + 1];
      for (int j = 0; j < i; j++) {
        odd[i] += abs(w[i][j]) % 2;
        posi[i] += max(0, w[i][j]);
        neg[i] += max(0, -w[i][j]);
      }
      hi[i] = posi[i];
      lo[i] = -neg[i];
    }
    tot = 0;
    nodes = 0;
    solve(0);
    cout << k << " " << id << " " << n << " " << tot << " " << nodes << endl;
  }
}
