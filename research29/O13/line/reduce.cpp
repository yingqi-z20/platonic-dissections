#include "../certificate/consistency.hpp"
// A position uses a collection of slot classes and exactly one h per selected
// class.
vector<U> key(const Seq &S, int k) {
  Table v({right(S[0], k), right(S[1], k), right(S[2], k)});
  Patterns p(v);
  vector<U> V;
  for (int i = 0; i < 3; i++)
    for (int h = 0; h < 48; h++)
      V.push_back(p.c[i][h]);
  sort(p.states.begin(), p.states.end());
  V.insert(V.end(), p.states.begin(), p.states.end());
  return V;
}
int main() {
  init();
  vector<int> H;
  for (int h = 0; h < 48; h++)
    if (act(h, V{1, 1, 0}) == V{1, 1, 0})
      H.push_back(h);
  assert(H.size() == 4);
  set<vector<U>> seen;
  Seq S;
  while (cin >> S[0] >> S[1] >> S[2]) {
    assert(pop(S[0]) == 6 && pop(S[1]) == 4 && pop(S[2]) == 3);
    vector<U> K;
    for (int h : H) {
      auto a = key(S, h);
      if (!h || a < K)
        K = std::move(a);
    }
    if (seen.insert(K).second)
      cout << S[0] << " " << S[1] << " " << S[2] << "\n";
  }
}
