#include "core.hpp"
using namespace bigone;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]);
  setup(mode);
  Signs stats(mode);
  string prefix = argv[2];
  auto reps = fixSum();
  for (int p = 0; p < 3; p++) {
    auto shapes =
        p == 0 ? allA(sw[0] | sw[2], sw[1] | sw[3]) : allA(sw[0], sw[p]);
    set<One> pairs, bare;
    set<One> three[4];
    int all = 0;
    for (W a : shapes)
      for (int c = 0; c < 24; c++) {
        if (!stats.passed(a, c))
          continue;
        all++;
        One item = {a, c};
        if (!p)
          for (int h : reps)
            item = min(item, moveBy({a, c}, h));
        pairs.insert(item);
        if (p) {
          int t = axis[inv24[c]][p];
          if (t && t != p) {
            int type = (p == 1) ? 1 : (t == 1) ? 2 : (t == 3) ? 3 : 0;
            V goal = type == 0   ? V{1, 2, 3}
                     : type == 1 ? V{1, -1, 2}
                     : type == 2 ? V{1, 2, -1}
                                 : V{2, 1, -1};
            auto from = [](int i) { return (i % 2 ? -1 : 1) * (1 + i / 2); };
            for (int h = 0; h < 48; h++)
              if (act(h, 1) == goal[0] && act(h, from(p)) == goal[1] &&
                  act(h, from(t)) == goal[2])
                three[type].insert(moveBy(item, h));
          }
        }
      }
    string base = prefix + string(1, "loa"[p]);
    cerr << mode << " " << base << " A " << shapes.size() << " eig " << all
         << " kept " << pairs.size() << " triple";
    save(base + ".in", pairs);
    for (int t = 0; t < 4; t++) {
      cerr << " " << three[t].size();
      if (p && !three[t].empty())
        save(base + to_string(t) + ".in", three[t]);
    }
    cerr << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
}
