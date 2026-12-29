// Exact cover of 14 * 120 labels on a fixed 14-site shape. No node limit.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask = __uint128_t;
constexpr Mask full = (Mask(1) << 120) - 1;
int mul[120][120];
int dir[120], neg;
long long step[12];
struct Edge {
    int start, end, h;
};
vector<Edge> read_shape() {
    long long X[14];
    for (auto &z : X) cin >> z;
    vector<Edge> edges;
    for (int x = 0; x < 14; ++x) {
        for (int h = 0; h < 120; ++h) {
            auto t = X[x] + step[dir[h]];
            int y = find(X, X + 14, t) - X;
            if (y < 14) edges.push_back({x, y, h});
        }
    }
    assert(edges.size() == 460);
    return edges;
}
struct Atom {
    int x, y;
    Mask a, b;
};
struct Cover {
    Mask left[14];
    vector<Atom> atoms;
    vector<int> rows[14][120];
    long long visits = 0;
    bool open(const Atom &e) const {
        return (left[e.x] & e.a) == e.a && (left[e.y] & e.b) == e.b;
    }
    bool solve() {
        ++visits;
        int best = 8;
        const vector<int> *chosen = nullptr;
        for (int i = 0; i < 14 && best > 1; ++i)
            for (int j = 0; j < 120 && best > 1; ++j) if (left[i] >> j & 1) {
                int count = 0;
                for (int z : rows[i][j]) if (open(atoms[z]) && ++count >= best) break;
                if (!count) return false;
                if (count < best) { best = count; chosen = &rows[i][j]; }
            }
        if (!chosen) return true;
        for (int z : *chosen) {
            const auto &e = atoms[z];
            if (!open(e)) continue;
            left[e.x] ^= e.a;
            left[e.y] ^= e.b;
            if (solve()) return true;
            left[e.x] ^= e.a;
            left[e.y] ^= e.b;
        }
        return false;
    }
    bool check(const vector<Edge> &shape, const vector<int> &A, const vector<int> &B) {
        for (auto &r : rows) for (auto &v : r) v.clear();
        atoms.clear();
        fill_n(left, 14, full);
        for (auto [x, y, h] : shape) {
            Mask start = 0, end = 0;
            for (int k : A) {
                int label = mul[k][h];
                rows[x][label].push_back(atoms.size());
                start |= Mask(1) << label;
            }
            for (int b : B) {
                int label = mul[mul[neg][b]][h];
                rows[y][label].push_back(atoms.size());
                end |= Mask(1) << label;
            }
            atoms.push_back({x, y, start, end});
        }
        return solve();
    }
};

int main() {
    for (auto &r : mul) for (int &z : r) cin >> z;
    for (int &v : dir) cin >> v;
    for (auto &v : step) cin >> v;
    int n, c;
    cin >> neg >> n >> c;
    vector<vector<Edge>> shapes;
    for (int h = 0; h < n; ++h) shapes.push_back(read_shape());
    Cover cover;
    long long checked = 0;
    for (int i = 0; i < c; ++i) {
        int k; cin >> k;
        assert(4 <= k && k <= 6);
        vector<int> A(k), B(7-k);
        for (int &u : A) cin >> u;
        for (int &u : B) cin >> u;
        assert(cin);
        for (int h = 0; h < 120; ++h) if (dir[h] == 0) {
            vector<int> shifted;
            for (int b : B) shifted.push_back(mul[b][h]);
            for (const auto &shape : shapes) {
                if (cover.check(shape, A, shifted)) {
                    cerr << "surviving assignment " << i << " twist " << h << endl;
                    return 1;
                }
                ++checked;
            }
        }
    }
    assert(cin);
    cout << checked << " " << cover.visits << endl;
}
