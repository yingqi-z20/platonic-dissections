#include "difference.hpp"
using namespace panel;
using Arr = array<int, 3>;
using Key = array<W, 6>;
struct List {
  map<Key, Tern> X;
  void insert(const Data &z, const Tern &t) {
    auto [it, ok] = X.emplace(z, t);
    if (!ok && t < it->second)
      it->second = t;
  }
  void save(const string &file) {
    ofstream f(file);
    for (auto &[z, t] : X) {
      f << lift(t[0]) << " " << lift(t[1]) << " " << lift(t[2]) << "\n";
    }
    assert(f);
  }
};
List neg, ortho, line[3];
const array<Arr, 3> order = {{{1, 0, 2}, {0, 1, 2}, {0, 2, 1}}};
const int pairs[3][3] = {{0, 3, 4}, {3, 1, 5}, {4, 5, 2}};
Data arrange(Data z, Arr k) {
  Data p;
  for (int i = 0; i < 3; i++)
    p[i] = z[k[i]];
  int n = 3;
  for (int i = 0; i < 3; i++)
    for (int j = i + 1; j < 3; j++) {
      W u = z[pairs[k[i]][k[j]]];
      p[n++] = k[i] < k[j] ? u : transform(u, reflect);
    }
  return p;
}
bool cap(W a, W c, int m, int x, int y) {
  int count[7]{};
  for (W r = a; r; r &= r - 1)
    count[3 + act(to48[top(r)], x)] += m;
  for (W r = c; r; r &= r - 1)
    count[3 + act(to48[top(r)], y)] += 4;
  for (int i = 0; i < 7; i++)
    if (count[i] != (i == 3 ? 0 : 4))
      return false;
  return true;
}
int n[3]{};
void attempt(const Data &z, const Tern &t, Arr e, int m) {
  Data u = arrange(z, e);
  Tern v{t[e[0]], t[e[1]], t[e[2]]};
  assert(valid(u, v));
  for (int x = -3; x <= 3; x++)
    if (x)
      for (int y = -3; y <= 3; y++)
        if (y && x != y && cap(v[0], v[2], m, x, y)) {
          for (int h = 0; h < 48; h++)
            if (act(h, x) == 1 && act(h, y) == (x == -y ? -1 : 2)) {
              (x == -y ? neg : ortho).insert(twist(u, h), twist(v, h));
            }
          n[x != -y]++;
        }
}
bool possible(const Patterns &p, Arr e, int x, int y) {
  W ok[3]{};
  for (int i = 0; i < 3; i++)
    if (i != 1) {
      W can = 0;
      for (int h = 0; h < 24; h++) {
        int val = act(to48[h], 1);
        if (val == (i == 0 ? -x : x) || val == (i == 0 ? -y : y))
          can |= mark(p.a[e[i]].slot[h]);
      }
      ok[e[i]] = can;
    }
  for (Tern w : p.words) {
    // All right translations of each word.
    for (int k = 0; k < 24; k++) {
      bool success = true;
      for (int i = 0; i < 3 && success; i++)
        for (W u = w[i]; u; u &= u - 1)
          if (!(ok[i] & mark(p.a[i].slot[M[top(u)][k]]))) {
            success = false;
            break;
          }
      if (success)
        return true;
    }
  }
  return false;
}
void endpoints(const Data &z, const Tern &t) {
  Patterns p(t[0], t[1], t[2]);
  for (int i = 0; i < 3; i++) {
    Tern u{};
    u[i] = 1;
    p.build(H ^ t[i], u, i);
  }
  assert(p.hull());
  p.stat();
  assert(diff(p, {0, 0, 0}) == z);
  for (int mid = 0; mid < 3; mid++) {
    Arr e = order[mid];
    for (int x = -3; x <= 3; x++)
      if (x)
        for (int y = -3; y <= 3; y++)
          if (y && abs(x) < abs(y) && possible(p, e, x, y)) {
            Data low{};
            int r = -1;
            for (int h = 0; h < 48; h++) {
              int a = act(h, x), b = act(h, y);
              if ((a != 1 || b != 2) && (a != 2 || b != 1))
                continue;
              auto w = twist(z, h);
              if (r < 0 || w < low) {
                low = w;
                r = h;
              }
            }
            assert(r >= 0);
            line[mid].insert(low, twist(t, r));
            n[2]++;
          }
  }
}
int main(int argc, char **argv) {
  setup(atoi(argv[1]));
  Data z;
  Tern t;
  int w;
  while (cin >> t[0]) {
    cin >> t[1] >> t[2];
    for (W &x : z)
      cin >> x;
    cin >> w;
    assert(cin && valid(z, t) && weight(z) == w);
    int m = pop(t[0]);
    if (m == 7)
      attempt(z, t, {1, 0, 2}, 4);
    else if (m == 5) {
      attempt(z, t, {1, 0, 2}, 2);
      attempt(z, t, {2, 0, 1}, 2);
      attempt(z, t, {1, 2, 0}, 1);
      attempt(z, t, {2, 1, 0}, 1);
    } else
      assert(false);
    endpoints(z, t);
  }
  assert(cin.eof());
  string root = argv[2];
  neg.save(root + "o.in");
  ortho.save(root + "a.in");
  for (int i = 0; i < 3; i++)
    line[i].save(root + "l" + to_string(i) + ".in");
  cerr << "raw " << n[0] << " " << n[1] << " " << n[2] << " normalized "
       << neg.X.size() << " " << ortho.X.size() << " ";
  for (auto &v : line)
    cerr << v.X.size() << " ";
  cerr << double(clock()) / CLOCKS_PER_SEC << endl;
  return 0;
}
