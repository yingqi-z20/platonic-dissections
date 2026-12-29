"""Relax the three-tip tests for fractional coverage. Generates C++ only in work/."""
from pathlib import Path
from subprocess import run, check_output
import os

if not __debug__:
    raise RuntimeError('run without -O')

base = Path(__file__).resolve().parent
root = base.parents[1]
work = base/'work'
work.mkdir(exist_ok=True)
pairs = (root/'pairs'/'three.cpp').read_text()
regular = (root/'regular'/'scan.cpp').read_text()

def once(text, before, after):
    assert text.count(before) == 1
    return text.replace(before, after)

# Use only unit propagation, with zeros on absent apexes imposed directly.
# A real row with two equal entries is NOT treated as a zero constraint.
a = pairs.index('    void undo(')
b = pairs.index('    bool solve()', a)
c = pairs.index('        // A variable that fails', b)
d = pairs.index('        return true; // undecided cases are kept', c)
pairs = pairs[:a] + pairs[b:c] + pairs[d:]
pairs = once(pairs, 'bool exact=false;', 'bool exact=false, zero=false;')
pairs = once(pairs, '        int ones=0,unset=0,last=-1;', '''
        if(c.zero) { assert(c.n==1 && !c.exact); return set_var(c.vars[0],0); }
        int ones=0,unset=0,last=-1;''')
pairs = once(pairs, '''            // Duplicating an entry in an at-most-one row forces zero.
            Row c; c.exact=labs[i]; c.n=c.exact?1:2;
            c.vars[0]=c.vars[1]=v;''','''            Row c; c.exact=labs[i]; c.zero=!labs[i];
            c.n=1; c.vars[0]=v;''')
pairs = once(pairs, 'n=2;n<=10;', 'n=3;n<=10;')
pairs = once(pairs, '    if(points>1) return 4;', '''
    if(points>1) return 4;
    // The only two additional cases without a previous geometric reason.
    if(p == Four{id,V{0,2,1,3},V{1,0,2,3},V{3,2,1,0}}) {
        assert(exceptions==2 && (absent==1 || absent==3));
        assert(points==1);
        int i=(absent==1?0:3), j=(absent==1?2:1);
        int k=3-i,l=3-j;
        assert(labels[i]==labels[k] && p[i][j]==p[k][l]);
        assert(p[j][i]==absent && p[l][k]!=absent);
        int e=min(i,j), u=5-max(i,j);
        assert(e<2 && u>=2 && labels[e]==labels[u]);
        cout<<"extra Y_"<<i<<j<<" absent="<<absent<<" mate "<<u<<"->"<<e<<endl;
        return 5;
    }''')
pairs = once(pairs, 'int counts[5]={};','int counts[6]={};')
pairs = once(pairs, 'int r=1;r<=4;', 'int r=1;r<=5;')
pairs = once(pairs, 'int main() {', 'int run2() {')
regular = once(regular[regular.index('#include <set>'):], 'int main() {', 'int run3() {')
source = work/'weakcheck.cpp'
target = work/'weakcheck'
source.write_text(pairs + '\n' + regular + '''
int main(){
    int a=run2();
    S.clear();
    int b=run3();
    return a||b;
}
''')
run([os.environ.get('CXX','c++'), '-std=c++17', '-O2', '-Wall', '-Wextra',
     '-fsanitize=undefined','-fno-sanitize-recover=all',str(source),'-o',str(target)], check=True)
out = check_output([str(target)], text=True)
assert out.count('PASS\n')==2 and out.count('extra Y_')==2
print(out,end='')
