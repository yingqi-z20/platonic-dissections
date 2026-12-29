from pathlib import Path
D=Path(__file__).resolve().parent

def build(src="compact",target="learn"):
    h=(D/(src+'.hpp')).read_text()
    h=h.replace('   bool dfs(',(D/'learn.inc').read_text()+'\n   bool dfs(')
    h=h.replace('       if(pick<0)return true;', '''       if(pick<0){
          int j=trylocal(t);
          if(j<0)return false;
          if(j>0)return dfs(t,depth,budget,next);
          return true;
       }''')
    assert 'trylocal(t);' in h
    h=h.replace('      return dfs(t,depth,budget,0);','''      assert(inc.size()<44000000);
      trials=eliminated=0;
      if(getenv("TRIES"))learnlimit=atoi(getenv("TRIES"));
      if(getenv("BATCH"))percall=atoi(getenv("BATCH"));
      bool value=dfs(t,depth,budget,0);
      if(getenv("REPORT"))cerr<<"learn "<<trials<<" "<<eliminated<<" "<<work<<" "<<node.size()<<" "<<forms.size()<<" "<<t.states.size()<<endl;
      return value;''')
    (D/(target+'.hpp')).write_text(h)
    s=(D/(src+'.cpp')).read_text().replace(src+'.hpp',target+'.hpp')
    (D/(target+'.cpp')).write_text(s)
if __name__=='__main__':build()
