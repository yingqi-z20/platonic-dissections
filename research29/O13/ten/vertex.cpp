#include "start.hpp"
using namespace ten;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]);
  setup(mode);
  Angular stats(mode);
  for (auto &x : items()) {
    if (argc > 3 && find(argv + 3, argv + argc, x.name) == argv + argc)
      continue;
    x.write(stats, argv[2], string(argv[2]) != "-");
  }
}
