#include "difference.hpp"
using namespace panel;
int main(int argc, char **argv) {
  setup(atoi(argv[1]));
  Inventory tab;
  tab.read();
  cerr << "all " << tab.total << " diff " << tab.tab.size() << " time "
       << double(clock()) / CLOCKS_PER_SEC << endl;
  tab.output();
}
