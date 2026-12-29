from pathlib import Path
src=Path('gate.hpp').read_text()
src=src[:src.index('   bool test(')]+Path('branch.inc').read_text()+'};\n'
src=src.replace('state[f]=v;','state[f]=v;storage.push_back(f);').replace('status[r]=v;', 'status[r]=v;trail.push_back(r);').replace('for(int p:requiredby[f]){','storage.push_back(-f-1);for(int p:requiredby[f]){').replace('prepare();','prepare();ordervars();')
Path('branch.hpp').write_text(src)
src=Path('gate.cpp').read_text().replace('gate.hpp','branch.hpp').replace('int i,k;', 'int i,k;int steps=atoi(argv[7]),budget=atoi(argv[8]);').replace('b.test(S[g])','b.test(S[g],steps,budget)')
Path('branch.cpp').write_text(src)
