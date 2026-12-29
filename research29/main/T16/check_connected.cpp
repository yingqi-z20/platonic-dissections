// Read 5*7 raw T16 witnesses from standard input. The format of one witness
// is defined in README.md. No search routine or floating point is used here.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Point = array<short, 4>;
using Byte = uint8_t;
using Edges = array<int, 4>;

void require(bool b, const char *why) {
    if (!b) throw runtime_error(why);
}
constexpr int choose3(int n) { return n*(n-1)*(n-2)/6; }
constexpr int volume(int n) { return choose3(n+3); }
constexpr int layer0[] = {0, volume(637), volume(637)+volume(638)};
vector<Byte> covered(layer0[2]+volume(639));
Point initial{};
int used = 0, max_extra = 0;

// Lexicographic order in the four base coordinates, first coordinate first.
int index_of(int n, Point b) {
    int d = n - b[0];
    return layer0[n-637] + volume(n) - volume(d)
         + b[1]*(d+1) - b[1]*(b[1]-1)/2 + b[2];
}
void mark(int n, Point b) {
    int id = index_of(n, b);
    if (!covered[id]) {
        initial = b;
        ++used;
        covered[id] = 1;
    }
}
bool excluded(Point b) {
    if (b[2] > b[3]) swap(b[2], b[3]);
    switch (b[0]) {
        case 8: return b==Point{8,255,11,365} || b==Point{8,314,35,282};
        case 87: return b==Point{87,2,274,274};
        case 257: return b==Point{257,348,16,16};
        case 457: return b==Point{457,176,3,3};
        case 608: return b==Point{608,7,11,11};
        case 621: return b==Point{621,3,6,8};
        default: return false;
    }
}
Point endpoint(Point x, int colour, int i) {
    for (short &v : x) --v;
    x[i] += 8;
    x[i ^ colour] -= 4;
    return x;
}
// The two ways of sending i,j to 0,1. Either parity can be used.
Point base(Point y, int colour, int i) {
    int j = i ^ colour;
    Point b{y[i], y[j], 0, 0};
    int pos = 2;
    for (int k=0; k<4; ++k) if (k!=i && k!=j) b[pos++] = y[k];
    return b;
}

// Kosaraju's algorithm with two explicit stacks.
vector<int> components(const vector<Edges>& out) {
    int m = int(out.size());
    vector<int> off(m+1);
    for (const auto& row : out)
        for (int y : row) if (y>=0) ++off[y+1];
    for (int i=0; i<m; ++i) off[i+1] += off[i];
    vector<int> rev(off[m]);
    {
        auto cursor = off;
        for (int u=0; u<m; ++u)
            for (int y : out[u]) if (y>=0) rev[cursor[y]++] = u;
    }
    vector<int> finish, stack, component(m,-1);
    vector<Byte> next(m,0);
    for (int root=0; root<m; ++root) {
        if (next[root]) continue;
        stack.push_back(root);
        while (!stack.empty()) {
            int v = stack.back();
            if (next[v]==4) {
                finish.push_back(v);
                stack.pop_back();
            } else {
                int w = out[v][next[v]++];
                if (w>=0 && !next[w]) stack.push_back(w);
            }
        }
    }
    require(int(finish.size())==m, "first DFS");
    for (auto it=finish.rbegin(); it!=finish.rend(); ++it) {
        int root = *it;
        if (component[root]>=0) continue;
        component[root] = root;
        stack.push_back(root);
        while (!stack.empty()) {
            int v = stack.back();
            stack.pop_back();
            for (int a=off[v]; a<off[v+1]; ++a) {
                int w = rev[a];
                if (component[w]>=0) continue;
                component[w] = root;
                stack.push_back(w);
            }
        }
    }
    return component;
}
struct Board {
    int n, first;
    vector<Point> points;
    // Direct lookup, indexed by first residue and three quotients.
    vector<int> lookup;
    static int key(Point p) {
        return ((p[0]%4 * 160 + p[0]/4)*160 + p[1]/4)*160 + p[2]/4;
    }
    explicit Board(const string& name)
        : n(stoi(name.substr(0,3))), first(name[3]-'0'), lookup(4*160*160*160,-1) {
        for (int t=0; t<4; ++t) {
            Point r{};
            int N = n;
            for (int j=0; j<4; ++j) {
                r[j] = (name[3+j]-'0'+t)%4;
                N -= r[j];
            }
            require(N>=0 && N%4==0, "wrong residue");
            N /= 4;
            for (int w=N; w>=0; --w)
                for (int x=N-w; x>=0; --x)
                    for (int y=N-w-x; y>=0; --y) {
                        Point p = r;
                        p[0] += 4*x; p[1] += 4*y;
                        p[2] += 4*(N-w-x-y); p[3] += 4*w;
                        require(lookup[key(p)]==-1, "duplicate site");
                        lookup[key(p)] = int(points.size());
                        points.push_back(p);
                    }
        }
    }
    int site(Point y) const {
        if (*min_element(y.begin(),y.end())<0) return -1;
        int v = lookup[key(y)];
        require(v>=0 && points[v]==y, "point outside residue component");
        return v;
    }
    int check() const {
        int size = int(points.size());
        vector<Byte> raw(size);
        cin.read(reinterpret_cast<char*>(raw.data()),size);
        require(cin.gcount()==size, "truncated witness");
        vector<int> owner(size,-1), centre;
        for (int x=0; x<size; ++x) if (raw[x]) {
            require(raw[x]>=64 && raw[x]<128, "bad centre byte");
            centre.push_back(x);
            for (int c=1; c<=3; ++c) {
                int i = (raw[x] >> (2*c-2)) & 3;
                Point y = endpoint(points[x],c,i);
                int v = site(y);
                require(v>=0 && !raw[v] && owner[v]==-1, "illegal or repeated leaf");
                require(!excluded(base(y,c,i)), "matching touches excluded position");
                owner[v] = 3*(int(centre.size())-1)+c-1;
            }
        }
        require(int(centre.size())*4==size, "coverage");
        int m = 3*int(centre.size());
        vector<Edges> out(m);
        for (int u=0; u<m; ++u) {
            Point x = points[centre[u/3]];
            int c = u%3+1;
            for (int i=0; i<4; ++i) {
                Point y = endpoint(x,c,i);
                int v = site(y);
                out[u][i] = (v<0 || excluded(base(y,c,i))) ? -1 : owner[v];
            }
            require(count(out[u].begin(),out[u].end(),u)==1,"missing matched arc");
        }
        auto scc = components(out);
        array<int,4> extra{};
        for (int u=0; u<m; ++u) {
            Point x = points[centre[u/3]];
            int c = u%3+1;
            for (int i=0; i<4; ++i) {
                int v = out[u][i];
                if (v<0 || scc[u]!=scc[v]) continue;
                if (u!=v) ++extra[(x[0]+4-first)%4];
                Point b = base(endpoint(x,c,i),c,i);
                mark(n,b);
                swap(b[2],b[3]);
                mark(n,b);
            }
        }
        max_extra = max(max_extra,*max_element(extra.begin(),extra.end()));
        return m + extra[0]+extra[1]+extra[2]+extra[3];
    }
};
void connectivity() {
    require(used>0,"empty graph");
    int reached = 1;
    deque<Point> q{initial};
    auto sum = [](Point p) { return p[0]+p[1]+p[2]+p[3]; };
    covered[index_of(sum(initial),initial)] = 0;
    while (!q.empty()) {
        Point p = q.front(); q.pop_front();
        int n = sum(p);
        for (int step : {-1,1}) {
            if (n+step<637 || n+step>639) continue;
            for (int i=0; i<4; ++i) {
                if (p[i]+step<0) continue;
                p[i] += step;
                int id = index_of(n+step,p);
                if (covered[id]) {
                    covered[id] = 0;
                    ++reached;
                    q.push_back(p);
                }
                p[i] -= step;
            }
        }
    }
    require(reached==used, "base graph disconnected");
}
int main() {
    ios::sync_with_stdio(false);
    int sites = 0;
    for (const string name : {"6370001","6370023","6380002","6380011",
                              "6380123","6390003","6390012"}) {
        Board b(name);
        for (int k=0; k<5; ++k) {
            int n = b.check();
            sites += int(b.points.size());
            cout << name << " table " << k << " eligible " << n
                 << " cumulative bases " << used << '\n' << flush;
        }
    }
    require(cin.get()==char_traits<char>::eof(),"trailing input");
    connectivity();
    cout<<"PASS. Checked "<<sites<<" sites. Connected bases "<<used
        <<". Max additional edges per phase "<<max_extra<<".\n";
}
