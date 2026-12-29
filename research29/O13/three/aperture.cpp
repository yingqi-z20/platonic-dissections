#define main earlierCorner
#include "../mixed/corner.cpp"
#undef main
List single, tri[4];
Arr seeds[4] = {{1, 2, 3}, {1, -1, 2}, {1, 2, -1}, {2, 1, -1}};
void triple(const Data &z, const Tern &t) {
  const int counts[] = {1, 3, 2};
  for (int p = 0; p < 4; p++)
    for (int h = 0; h < 48; h++) {
      int occ[7]{};
      bool good = true;
      for (int i = 0; i < 3 && good; i++) {
        int x = act(inv[h], seeds[p][i]);
        for (W v = t[i]; v; v &= v - 1) {
          int &c = occ[act(to48[top(v)], x) + 3];
          c += counts[i];
          if (c > 4) {
            good = false;
            break;
          }
        }
      }
      if (good)
        tri[p].insert(twist(z, h), twist(t, h));
    }
}
int main(int argc, char **argv) {
  setup(atoi(argv[1]));
  Data z;
  Tern t;
  int w;
  int count = 0;
  while (cin >> t[0]) {
    cin >> t[1] >> t[2];
    for (W &x : z)
      cin >> x;
    cin >> w;
    assert(cin && valid(z, t) && weight(z) == w);
    assert(pop(t[0]) == 6 && pop(t[1]) == 4 && pop(t[2]) == 3);
    int types = 0;
    for (int i = 1; i <= 3; i++) {
      int d = 0;
      for (W x = t[0]; x; x &= x - 1)
        d |= 1 << (act(to48[top(x)], i) + 3);
      int e = __builtin_popcount(d);
      if (e == 6) {
        for (int h = 0; h < 48; h++)
          if (abs(act(h, i)) == 1)
            single.insert(twist(z, h), twist(t, h));
      }
      types |= 1 << e;
    }
    if ((types >> 3) & 1)
      attempt(z, t, {0, 1, 2}, 2);
    if ((types >> 5) & 1)
      triple(z, t);
    endpoints(z, t);
    if (++count % 10000 == 0)
      cerr << "rows " << count << " " << single.X.size() << " " << neg.X.size()
           << " " << ortho.X.size() << " " << n[2] << " "
           << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(cin.eof());
  string root = argv[2];
  single.save(root + "s.in");
  neg.save(root + "o.in");
  ortho.save(root + "a.in");
  for (int i = 0; i < 3; i++)
    line[i].save(root + "l" + to_string(i) + ".in");
  for (int i = 0; i < 4; i++)
    tri[i].save(root + "t" + to_string(i) + ".in");
  cerr << "total " << count << " one " << single.X.size() << " pair "
       << neg.X.size() << " " << ortho.X.size() << " line ";
  for (auto &v : line)
    cerr << v.X.size() << " ";
  cerr << " tri ";
  for (auto &v : tri)
    cerr << v.X.size() << " ";
  cerr << double(clock()) / CLOCKS_PER_SEC << endl;
}
