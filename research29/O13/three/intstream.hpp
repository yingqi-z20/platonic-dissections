#pragma once
#include <cassert>
#include <cstdio>
struct Digits {
  static constexpr int size = 1 << 16;
  unsigned char data[size];
  int i = 0, n = 0;
  int read() {
    if (i >= n) {
      n = fread(data, 1, size, stdin);
      i = 0;
      if (!n) {
        assert(feof(stdin));
        return EOF;
      }
    }
    return data[i++];
  }
  long long number(bool optional = false) {
    int c;
    do {
      c = read();
      if (c == EOF) {
        assert(optional);
        return -1;
      }
    } while (c <= 32);
    int s = 1;
    if (c == '-') {
      s = -1;
      c = read();
    }
    assert(c >= '0' && c <= '9');
    long long x = 0;
    do {
      assert(x <= 10000000000LL);
      x = x * 10 + c - '0';
      c = read();
    } while (c >= '0' && c <= '9');
    assert(c <= 32);
    assert(s == 1 || !optional);
    return s * x;
  }
};
