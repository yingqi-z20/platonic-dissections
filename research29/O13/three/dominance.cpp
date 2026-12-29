#define main simpleCover
#include "../mixed/cover.cpp"
#undef main
struct Large {
  map<W, int> count;
  map<W, vector<Cover *>> valid0;
  map<W, Cover> bins;
  Inventory tab;
  void fill(vector<pair<Data, Tern>> &v) {
    for (auto &[z, t] : v)
      count[z[0]]++;
    for (auto [x, n] : count)
      bins.try_emplace(x, n);
    for (auto [x, n] : count)
      for (int i = 0; i < 48; i++) {
        W a = twist(x, i);
        auto [it, ok] = valid0.try_emplace(a);
        if (!ok)
          continue;
        for (auto &[y, q] : bins)
          if (!(a & ~y))
            it->second.push_back(&q);
      }
    sort(v.begin(), v.end(),
         [](auto &a, auto &b) { return weight(a.first) > weight(b.first); });
    for (auto &[z, t] : v) {
      bool ok = true;
      for (int i = 0; i < 48 && ok; i++) {
        auto &l = valid0.at(twist(z[0], i));
        if (l.empty())
          continue;
        Data b = twist(z, i);
        for (auto p : l)
          if (p->test(b)) {
            ok = false;
            break;
          }
      }
      if (ok) {
        bins.at(z[0]).add(z);
        tab.tab.emplace(z, t);
      }
    }
  }
};
int main(int argc, char **argv) {
  setup(atoi(argv[1]));
  Data d;
  Tern t;
  vector<pair<Data, Tern>> v;
  int w;
  while (cin >> t[0]) {
    cin >> t[1] >> t[2];
    for (auto &x : d)
      cin >> x;
    cin >> w;
    assert(cin && valid(d, t) && w == weight(d));
    v.emplace_back(d, t);
  }
  assert(cin.eof());
  Large h;
  h.fill(v);
  cerr << "total " << v.size() << " max " << h.tab.tab.size() << " groups "
       << h.bins.size() << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
  h.tab.output();
}
