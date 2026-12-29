#pragma once
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>
using namespace std;
// A small bounded CDCL search for testing integer placements. A timeout stays a
// candidate.
struct CNF {
  struct Watch {
    int id, next;
  };
  int n;
  vector<int> arena, reason, trail, level, bounds;
  vector<vector<Watch>> watch;
  vector<signed char> value, phase;
  vector<char> seen;
  int head = 0, depth = 0, conflicts = 0;
  bool ok = true;
  vector<double> score;
  vector<int> heap, pos;
  double bump = 1.0;
  static int idx(int x) { return 2 * abs(x) + (x < 0); }
  CNF(int n)
      : n(n), reason(n + 1), level(n + 1), watch(2 * n + 2), value(n + 1),
        phase(n + 1, -1), seen(n + 1), score(n + 1), pos(n + 1) {
    heap.reserve(n);
    for (int v = 1; v <= n; v++) {
      pos[v] = heap.size();
      heap.push_back(v);
    }
  }
  int val(int x) { return x < 0 ? -value[-x] : value[x]; }
  bool order(int v, int w) {
    return score[v] > score[w] || (score[v] == score[w] && v < w);
  }
  void up(int u) {
    int i = pos[u];
    assert(i >= 0);
    while (i > 0 && order(u, heap[(i - 1) / 2])) {
      int j = (i - 1) / 2;
      heap[i] = heap[j];
      pos[heap[i]] = i;
      i = j;
    }
    heap[i] = u;
    pos[u] = i;
  }
  int choose() {
    while (!heap.empty()) {
      int v = heap[0];
      int u = heap.back();
      heap.pop_back();
      pos[v] = -1;
      if (heap.size()) {
        int i = 0;
        while (2 * i + 1 < int(heap.size())) {
          int j = 2 * i + 1;
          if (j + 1 < int(heap.size()) && order(heap[j + 1], heap[j]))
            j++;
          if (!order(heap[j], u))
            break;
          heap[i] = heap[j];
          pos[heap[i]] = i;
          i = j;
        }
        heap[i] = u;
        pos[u] = i;
      }
      if (!value[v])
        return v;
    }
    return 0;
  }
  bool put(int x, int rid) {
    int v = abs(x);
    if (value[v])
      return val(x) > 0;
    value[v] = phase[v] = x < 0 ? -1 : 1;
    reason[v] = rid;
    trail.push_back(x);
    level[v] = depth;
    return true;
  }
  int add(const int *a, int k) {
    if (k < 2) {
      if (!k || !put(a[0], -1))
        ok = false;
      return -1;
    }
    int id = arena.size();
    arena.push_back(k);
    for (int j = 0; j < k; j++)
      arena.push_back(a[j]);
    for (int j = 0; j < 2; j++)
      watch[idx(a[j])].push_back({id, a[1 - j]});
    return id;
  }
  void exactly(const int *a, int k) {
    add(a, k);
    for (int i = 0; i < k; i++)
      for (int j = 0; j < i; j++) {
        int edge[] = {-a[i], -a[j]};
        add(edge, 2);
      }
  }
  void unit(int x) { add(&x, 1); }
  int propagate() {
    while (head < int(trail.size())) {
      int x = -trail[head++];
      auto &a = watch[idx(x)];
      int r = 0, end = a.size();
      for (int i = 0; i < end; i++) {
        Watch w = a[i];
        if (val(w.next) > 0) {
          a[r++] = w;
          continue;
        }
        int *b = &arena[w.id] + 1;
        int k = b[-1];
        if (b[0] == x)
          swap(b[0], b[1]);
        assert(b[1] == x);
        int y = b[0];
        if (val(y) > 0) {
          a[r++] = {w.id, y};
          continue;
        }
        int j = 2;
        while (j < k && val(b[j]) < 0)
          j++;
        if (j < k) {
          swap(b[1], b[j]);
          watch[idx(b[1])].push_back({w.id, y});
          continue;
        }
        a[r++] = {w.id, y};
        if (!put(y, w.id)) {
          for (int t = i + 1; t < end; t++)
            a[r++] = a[t];
          a.resize(r);
          return w.id;
        }
      }
      a.resize(r);
    }
    return -1;
  }
  void cancel(int h) {
    if (h >= depth)
      return;
    while (int(trail.size()) > bounds[h]) {
      int v = abs(trail.back());
      trail.pop_back();
      value[v] = 0;
      if (pos[v] < 0) {
        pos[v] = heap.size();
        heap.push_back(v);
        up(v);
      }
    }
    head = trail.size();
    bounds.resize(h);
    depth = h;
  }
  void learn(int id) {
    int m = 0, i = trail.size(), x = 0, high = 0;
    vector<int> answer(1, 0);
    do {
      assert(id >= 0);
      for (int j = 1; j <= arena[id]; j++) {
        int t = arena[id + j], u = abs(t);
        if (u == abs(x) || seen[u] || !level[u])
          continue;
        assert(val(t) < 0);
        seen[u] = 1;
        score[u] += bump;
        if (pos[u] >= 0)
          up(u);
        if (level[u] == depth)
          m++;
        else {
          answer.push_back(t);
          if (level[u] > high)
            high = level[u], swap(answer[1], answer.back());
        }
      }
      assert(m);
      do {
        assert(i > 0);
        x = trail[--i];
      } while (!seen[abs(x)]);
      seen[abs(x)] = 0;
      id = reason[abs(x)];
    } while (--m);
    answer[0] = -x;
    for (int t : answer)
      seen[abs(t)] = 0;
    cancel(high);
    int r = add(answer.data(), answer.size());
    bool forced = put(-x, r);
    assert(forced);
    bump *= 1.05263;
    if (bump > 1e80) {
      for (auto &v : score)
        v *= 1e-80;
      bump *= 1e-80;
    }
  }
  int solve(int limit) {
    if (!ok)
      return 0;
    int restart = 120;
    for (;;) {
      int x = propagate();
      if (x >= 0) {
        if (depth == 0)
          return 0;
        if (++conflicts > limit)
          return -1;
        learn(x);
        continue;
      }
      if (conflicts >= restart && depth > 0) {
        cancel(0);
        restart += 120 + (restart / 6);
        continue;
      }
      int v = choose();
      if (!v)
        return 1;
      bounds.push_back(trail.size());
      depth++;
      put(v * phase[v], -1);
    }
  }
};
