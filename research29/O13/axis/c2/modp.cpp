#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using List = array<int, 11>;
List A, B, a, b, L;
int n, m, id;
int bucket[11][11];
int total, rem;
void check() {
  int c[8] = {};
  for (int i = 0; i < n; ++i)
    for (int j = 0; j <= i; ++j) {
      int h = a[i] * a[j] - b[i] * b[j];
      int k = bucket[i][j];
      if (i == j)
        c[7] += h;
      c[k] += (k == 0 && i != j ? 2 : 1) * h;
    }
  int r = 0;
  for (auto x : c)
    r = gcd(r, x);
  if (r <= 1)
    return;
  for (int p : {3, 5, 7, 11, 13})
    if (r % p == 0) {
      ++total;
      // Need at least one change from raw D at the level of pair coefficients.
      bool diff = false;
      for (int i = 0; i < n; ++i)
        for (int j = 0; j < i; ++j) {
          if ((a[i] * a[j] - b[i] * b[j] - A[i] * A[j] + B[i] * B[j]) % p != 0)
            diff = true;
        }
      if (!diff)
        continue;
      bool match = false;
      for (int i = 1; i < n; ++i)
        if ((a[i] - b[i]) % p != 0) {
          for (int j = 1; j < n; ++j)
            if ((a[j] - b[j]) % p != 0) {
              for (int k = 1; k < n; ++k)
                if ((a[k] + b[k]) % p != 0 && (a[k] - b[k]) % p == 0 &&
                    (A[k] + B[k] >= 2)) {
                  if ((L[i] + L[j] - L[k]) % 13)
                    continue;
                  // leading F and final F force all singletons to be between i
                  // and j.
                  bool good = true;
                  int last = 0;
                  for (int w = 1; w < n; ++w)
                    if ((a[w] - b[w]) % p != 0)
                      ++last;
                  if ((i == j) != (last == 1))
                    good = false;
                  if (A[i] != B[i] && A[j] != B[j]) {
                    bool extra = false;
                    for (int w = 1; w < n; ++w)
                      if (A[w] != B[w] && (a[w] - b[w]) % p == 0)
                        extra = true;
                    // min true <= i, max true <= j unless some extra unbalanced
                    // layer
                    if (!extra)
                      good = false;
                  }
                  if (good)
                    match = true;
                }
            }
        }
      if (!match)
        continue;
      ++rem;
      cout << id << " " << p;
      for (int i = 0; i < n; ++i)
        cout << " " << a[i] << " " << b[i];
      cout << "\n";
    }
}
void dfs(int j) {
  if (j == n) {
    check();
    return;
  }
  for (a[j] = A[j]; a[j] >= -A[j]; a[j] -= 2)
    for (b[j] = B[j]; b[j] >= -B[j]; b[j] -= 2)
      dfs(j + 1);
}
int main() {
  while (cin >> id >> m >> n) {
    assert(n <= 11);
    for (int j = 0; j < n; ++j) {
      cin >> L[j] >> A[j] >> B[j];
      for (int k = 0; k <= j; ++k) {
        int d = abs(L[j] - L[k]);
        bucket[j][k] = min(d, 13 - d);
      }
    }
    assert(A[0] == 1 && B[0] == 1);
    a[0] = b[0] = 1;
    dfs(1);
  }
  cerr << total << " " << rem << endl;
}
