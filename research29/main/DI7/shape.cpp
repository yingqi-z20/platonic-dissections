// Enumerate induced connected sets of the given size, up to translations.
// Called by check_clusters.py. This version rebuilds the boundary from scratch.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <utility>
#include <array>
#include <set>
using namespace std;
using Key = int64_t;
struct Adj {
    Key y;
    int occupied;  // Bits for chosen sites adjacent to y
    int steps;     // Corresponding directions FROM y
    bool operator<(const Adj &o) const { return y < o.y; }
};
struct Choice {
    int neighbors;
    int gain;
    Key y;
};
int sizeGoal, m, floorDegree;
vector<Key> dir, sites;
set<Key> forbidden;
int required[4096];
long long visits, solutions;

int missing(const Adj &a) {
    if (m == 12) return required[a.steps];
    return max(0, floorDegree - __builtin_popcount(a.occupied));
}

void extend() {
    ++visits;
    const int n = sites.size();
    const int room = sizeGoal - n;
    int needed = 0, unsatisfied = 0;
    int demand[20] = {}, available[20] = {};
    // Enumerate boundary sites and their contacts with current vertices.
    vector<Adj> list;
    list.reserve(n * m);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            Key y = sites[i] - dir[j];
            if (y >= 0) list.push_back({y, 1 << i, 1 << j});
        }
        list.push_back({sites[i], 0, 0});
    }
    sort(list.begin(), list.end());
    vector<Adj> possible;
    for (int i = 0; i < int(list.size());) {
        Adj a = list[i++];
        while (i < int(list.size()) && list[i].y == a.y) {
            a.occupied |= list[i].occupied;
            a.steps |= list[i++].steps;
        }
        int d = missing(a);
        auto it = find(sites.begin(), sites.end(), a.y);
        if (it != sites.end()) {
            if (d > room) return;
            if (d) {
                int j = it - sites.begin();
                demand[j] = d;
                needed += d;
                unsatisfied |= 1 << j;
            }
        } else if (d < room && !forbidden.count(a.y)) {
            // Upon adding this site, only room - 1 more neighbors can be added.
            possible.push_back(a);
        }
    }
    if (!room) {
        ++solutions;
        cout << "+";
        for (Key y : sites) cout << ' ' << y;
        cout << '\n';
        return;
    }

    vector<Choice> options;
    for (const auto &a : possible) {
        int contacts = a.occupied & unsatisfied;
        if (unsatisfied && !contacts) continue;
        for (int x = contacts; x; x &= x - 1) ++available[__builtin_ctz(x)];
        options.push_back({a.occupied, __builtin_popcount(contacts), a.y});
    }
    // Each current vertex needs at least demand[i] new contacts.
    int pivot = -1, slack = int(options.size());
    for (int i = 0; i < n; ++i) if (demand[i]) {
        if (available[i] < demand[i]) return;
        if (available[i] - demand[i] < slack) {
            slack = available[i] - demand[i];
            pivot = i;
        }
    }
    sort(options.begin(), options.end(), [](auto a, auto b) {
        if (a.gain != b.gain) return a.gain > b.gain;
        return a.y < b.y;
    });
    int bound = 0;
    for (int j = 0; j < room && j < int(options.size()); ++j)
        bound += options[j].gain;
    if (bound < needed) return;

    // Branch by the first chosen neighbor in this list. Without a deficient
    // vertex, connectedness alone still guarantees a new neighbor.
    vector<Key> excluded;
    for (const auto &a : options) {
        if (pivot >= 0 && !(a.neighbors & (1 << pivot))) continue;
        if (int(excluded.size()) > slack) break;
        sites.push_back(a.y);
        extend();
        sites.pop_back();
        forbidden.insert(a.y);
        excluded.push_back(a.y);
    }
    for (auto y : excluded) forbidden.erase(y);
}

int main() {
    int instance;
    while (cin >> instance >> sizeGoal >> m >> floorDegree) {
        assert(sizeGoal <= 19 && sizeGoal >= 2 && (m == 12 || m == 20 || m == 30));
        dir.resize(m);
        vector<Key> positive;
        for (auto &y : dir) { cin >> y; if (y > 0) positive.push_back(y); }
        assert(2 * int(positive.size()) == m);
        if (m == 12) for (auto &z : required) cin >> z;
        assert(cin);
        visits = solutions = 0;
        // The root is the least point. Fix all its neighbors at once.
        for (int H = 1; H < (1 << positive.size()); ++H) {
            if (__builtin_popcount(H) >= sizeGoal) continue;
            Adj root{0, H, 0};
            for (int j = 0; j < int(positive.size()); ++j)
                if ((H >> j) & 1)
                    root.steps |= 1 << (find(dir.begin(), dir.end(), positive[j]) - dir.begin());
            if (missing(root)) continue;
            sites.assign(1, 0);
            forbidden.clear();
            for (int j = 0; j < int(positive.size()); ++j) {
                if ((H >> j) & 1) sites.push_back(positive[j]);
                else forbidden.insert(positive[j]);
            }
            extend();
        }
        cout << "= " << instance << ' ' << visits << ' ' << solutions << endl;
    }
    return 0;
}
