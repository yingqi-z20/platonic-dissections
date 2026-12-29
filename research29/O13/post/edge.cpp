#include "setup.hpp"
using namespace post;
struct Walk {
  unsigned adj[25]{};
  Walk(const vector<State> &line) {
    for (auto &x : line)
      adj[x.before(0)] |= 1u << x.after(0);
    for (int k = 0; k < 25; k++)
      for (int i = 0; i < 25; i++)
        if (adj[i] >> k & 1)
          adj[i] |= adj[k];
  }
  bool works(int i, unsigned ends) const { return bool(adj[i] & ends); }
};
int main(int argc, char **argv) {
  setup();
  int k = atoi(argv[1]), b = atoi(argv[2]);
  int d = k == 13 ? 2 : 4, s = 8 / d, a = k - b;
  auto h = build(k, b);
  U vertex = impossible(V{}), edgeP = impossible(D[0]);
  assert(pop(vertex) == 8 && pop(edgeP) == 5);
  long long first = 0, second = 0, third = 0, parts = 0, words = 0, over = 0;
  int limit = argc > 3 ? atoi(argv[3]) : int(h.size());
  for (int n = 0; n < min(limit, int(h.size())); n++) {
    auto &t = h[n];
    Listing l(t, 48 / a);
    auto tips = l.list(s, K, vertex, s, true);
    if (tips.empty())
      continue;
    first++;
    // A perturbation strictly inside one vertex cone is strictly outside
    // the cone at the other end of the edge. No flow in either direction
    // at that end. A second perturbation puts both endpoints outside.
    constexpr unsigned ends = 1u;
    auto line = l.list((20 + a - 1) / a, ALL, edgeP, -1);
    if (line.empty())
      continue;
    second++;
    words += line.size();
    over = max(over, (long long)line.size());
    Walk walk(line);
    int viable = 0;
    for (auto &x : tips) {
      bool ok = walk.works(0, ends);
      for (int j = 0; j < 4; j++)
        if (!walk.works(x.after(j), ends))
          ok = false;
      if (ok)
        viable++;
    }
    if (viable) {
      third++;
      parts += viable;
      cout << n << " " << viable << " " << line.size() << "\n";
    }
    if (n % 1000 == 0)
      cerr << n << " " << first << " " << second << " " << third << " " << words
           << " " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  cerr << "done " << k << " " << b << " " << h.size() << " " << first << " "
       << second << " " << third << " " << parts << " " << words << " " << over
       << " " << double(clock()) / CLOCKS_PER_SEC << endl;
  return 0;
}
