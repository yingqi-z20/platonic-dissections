#pragma once
// Positive coefficient space intersected with strict and weak halfspaces.
// Each distinct extreme ray records the constraints on which it is positive.
struct Cone {
  using l = long long;
  using wide = __int128;
  static constexpr l limit = 1000000000000LL;
  struct Ray {
    array<l, dim> w{};
    U support = 0;
    l dot(const Sgn &a) const {
      l v = 0;
      for (int i = 0; i < dim; i++) {
        assert(abs(a[i]) < 100000);
        v += w[i] * a[i];
      }
      return v;
    }
  };
  vector<Ray> rays;
  U strict;
  int k;
  explicit Cone(int n) : strict(bit(n) - 1), k(n) {
    for (int i = 0; i < n; i++) {
      Ray x;
      x.support = bit(i);
      x.w[i] = 1;
      rays.push_back(x);
    }
  }
  // Return 0 for false, 1 for true, -1 for undetermined (a dot x <=0).
  int known(const Sgn &a) const {
    U covered = 0;
    bool pos = false, neg = false;
    for (const auto &x : rays) {
      l v = x.dot(a);
      pos |= v > 0;
      neg |= v < 0;
      if (pos && neg)
        return -1;
      if (!v)
        covered |= x.support;
    }
    if (!pos)
      return 1;
    return !(strict & ~covered) ? -1 : 0;
  }
  static wide gcd128(wide a, wide b) {
    while (b) {
      wide c = a % b;
      a = b;
      b = c;
    }
    return a;
  }
  bool cut(const Sgn &a, bool value) {
    // val = 1 requires -a dot x >=0, val = 0 requires a dot x >0.
    if (k == 63 || rays.size() > 190)
      return true;
    int z = known(a);
    if (z >= 0)
      return z == value;
    vector<Ray> keep;
    vector<pair<int, l>> P, N;
    for (int i = 0; i < int(rays.size()); i++) {
      auto &x = rays[i];
      l v = x.dot(a) * (value ? -1 : 1);
      if (v >= 0) {
        keep.push_back(x);
        if (v > 0) {
          P.emplace_back(i, v);
          keep.back().support |= bit(k);
        }
      } else
        N.emplace_back(i, -v);
    }
    if (!value && P.empty())
      return false;
    if (N.empty() && (value || P.size() == rays.size()))
      return true;
    for (auto [i, p] : P)
      for (auto [j, n] : N) {
        const Ray &u = rays[i];
        const Ray &v = rays[j];
        U mask = u.support | v.support;
        bool edge = true;
        for (int h = 0; h < int(rays.size()); h++)
          if (h != i && h != j && !(rays[h].support & ~mask)) {
            edge = false;
            break;
          }
        if (!edge)
          continue;
        Ray y;
        y.support = mask;
        wide g = 0;
        for (int h = 0; h < dim; h++)
          g = gcd128(g, wide(u.w[h]) * n + wide(v.w[h]) * p);
        assert(g > 0);
        for (int h = 0; h < dim; h++) {
          wide z = (wide(u.w[h]) * n + wide(v.w[h]) * p) / g;
          if (z > limit)
            return true; // Discard this whole cut, keep old cone.
          y.w[h] = l(z);
        }
        keep.push_back(y);
      }
    if (!value)
      strict |= bit(k);
    k++;
    rays.swap(keep);
    U covered = 0;
    for (auto &x : rays)
      covered |= x.support;
    return !(strict & ~covered);
  }
  // Keep the constraints that can still cut a proper face. A zero set
  // equal to another one is redundant for face incidence. For strict
  // supports only another strict support may cause it to be dropped.
  void shrink(){
    U all=~U(0),any=0;
    for(const auto &r:rays){all&=r.support;any|=r.support;}
    U keep=any&~all;
    for(int i=0;i<k;i++)if(keep&bit(i)){
      U cand=keep&~bit(i);
      if(strict&bit(i))cand&=strict;
      for(auto &r:rays)cand&=(r.support&bit(i))?r.support:~r.support;
      if(cand)keep&=~bit(i);
    }
    auto pack=[keep](U a){
       U r=0;int j=0;
       for(U x=keep;x;x&=x-1,j++)if(a&bit(top(x)))r|=bit(j);
       return r;
    };
    for(auto&r:rays)r.support=pack(r.support);
    strict=pack(strict);k=pop(keep);
    if(!strict&&k<63){
       strict=bit(k++);
       for(auto&r:rays)r.support|=strict;
    }
  }
};
