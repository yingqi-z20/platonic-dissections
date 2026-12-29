struct Region {
  string name;
  int ac, kind, k;
  T t{};
  Problem p;
  vector<Seq> keep;
  long long raw = 0, permitted = 0, quick = 0;
  Region(string s, int a, int situ, int r, T z)
      : name(s), ac(a), kind(situ), k(r), t(z), p(z, a) {
    p.build();
  }
  bool viable(const Choice &X) {
    if (kind == 1)
      return X.ordinary(ac);
    if (kind == 2)
      return X.three(1, 2, 3);
    if (3 <= kind && kind <= 5) {
      int i = kind - 3;
      int s[3];
      s[i] = -2;
      s[(i + 1) % 3] = 1;
      s[(i + 2) % 3] = -1;
      return X.three(s[0], s[1], s[2]);
    }
    return true;
  }
  bool centroid(const Choice &X) {
    Mat S = sum3(X.a.M[0], X.b.M[0], X.c.M[0]);
    auto test = [&](V v) {
      bool neg = false, pos = false;
      for (int u = 0; u < k; u++) {
        int h = 0;
        for (int i = 0; i < 3; i++) {
          auto &a = (i == 0 ? X.a : i == 1 ? X.b : X.c);
          for (int j = 0; j < 3; j++)
            h += dot(v, a.M[0][j]) * t[i][u][j];
        }
        neg |= h < 0;
        pos |= h > 0;
      }
      return neg == pos;
    };
    if (det(S))
      return true;
    for (int i = 0; i < 3; i++) {
      V v = cross(S[i], S[(i + 1) % 3]);
      if (v != V{})
        return test(v);
    }
    for (auto x : S)
      if (x != V{}) {
        for (V e : {V{1, 0, 0}, V{0, 1, 0}, V{0, 0, 1}})
          if (!test(cross(x, e)))
            return false;
        return true;
      }
    for (V e : {V{1, 0, 0}, V{0, 1, 0}, V{0, 0, 1}})
      if (!test(e))
        return false;
    return true;
  }
  void add(const Choice &X) {
    if (!viable(X))
      return;
    ++raw;
    if (!centroid(X))
      return;
    ++permitted;
    Seq s = {X.a.set, X.b.set, X.c.set};
    Table w(s);
    if (!p.quick(w))
      return;
    ++quick;
    keep.push_back(s);
  }
  void write() {
    cerr << name << " " << raw << " " << permitted << " " << quick << " "
         << double(clock()) / CLOCKS_PER_SEC << endl;
    if (keep.empty())
      return;
    cout << name << " " << ac << " " << keep.size() << " 1\n";
    for (auto r : keep)
      cout << r[0] << " " << r[1] << " " << r[2] << "\n";
    cout << k;
    for (int u = 0; u < k; u++)
      for (int i = 0; i < 3; i++)
        for (int x : t[i][u])
          cout << " " << x;
    cout << "\n";
  }
};
