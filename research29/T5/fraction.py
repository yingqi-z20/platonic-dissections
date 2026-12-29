"""Build density versions of the four-corner interval checks. See fraction.md."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent / 'tetra5'
DEST = HERE / 'work' / 'fraction'
DEST.mkdir(parents=True, exist_ok=True)


def change(name, *patches):
    s = (SRC / name).read_text()
    for a, b in patches:
        assert s.count(a) == 1, (name, a, s.count(a))
        s = s.replace(a, b)
    (DEST / name).write_text(s)


add = ('struct Patterns {', 'struct Patterns {\n' + (HERE/'fractional.inc').read_text())
change('tetra_interval.hpp', add)
change('solid.hpp')
change('double.cpp', add, ('''for(Mask m:(type==1?p.q:type==2?p.d:p.world))if(!(m&~allow)){
                ids[last++]=k;
                break;
            }''',
    '''bool yes=false;
            for(Mask m:(type==1?p.q:type==2?p.d:p.world))if(!(m&~allow)){yes=true;break;}
            if(yes||p.possible(allow,type))ids[last++]=k;'''))
change('high.cpp', ('''for(Mask m:(type==1?f.q:type==2?f.d:f.world))if(!(m&~mask)){ids[last++]=k;break;}''',
    '''bool yes=false;
            for(Mask m:(type==1?f.q:type==2?f.d:f.world))if(!(m&~mask)){yes=true;break;}
            if(yes||f.possible(mask,type))ids[last++]=k;'''))
change('half.cpp',
    ('''for(Mask m:family[all[k].pack].world)if(!(m&~ok)){ids[last++]=k;break;}''',
    '''bool yes=false;
                for(Mask m:family[all[k].pack].world)if(!(m&~ok)){yes=true;break;}
                if(yes||family[all[k].pack].possible(ok,0))ids[last++]=k;'''),
    ('''for(Mask w:(type==1?p.q:p.d))if(!(w&~mask)){ids[last++]=k;break;}''',
    '''bool yes=false;
            for(Mask w:(type==1?p.q:p.d))if(!(w&~mask)){yes=true;break;}
            if(yes||p.possible(mask,type))ids[last++]=k;'''))
change('near.cpp',
    ('''if(!(m&~ok))return true;
        return false;''',
    '''if(!(m&~ok))return true;
        return p.possible(ok,isQ?1:2);'''))


def orbit(letter, test):
    return (f'''if(!({letter}&bad))return true;
        }}
        return false;''',
    f'''if(!({letter}&bad))return true;
        }}
        // Finish scanning unknown members only if still necessary.
        Mask allbits=full|(full<<24);
        for(Mask left=allbits&~(bad|good);left;left&=left-1){{
            if(!p.possible(allbits&~bad,isq?1:2))return false;
            int k=__builtin_ctzll(left),j=k%24;
            {test}
            else bad|=bit(k);
        }}
        return p.possible(allbits&~bad,isq?1:2);''')


change('wide.cpp', ('if(!yes)return false;', 'if(!yes&&!p.possible(ok,0))return false;'),
       orbit('w', '''Ball y[capacity];
            for(int i=0;i<n;++i)y[i]={per(group[j],t[i].x),t[i].e};
            if(unary(y,k<24))good|=bit(k);'''))
change('annulus.cpp', orbit('m', '''Point y[cap];for(int i=0;i<n;++i)y[i]=t[i].perm(group[j]);
            if(member(y,k<24,j==0&&isq==(k<24)?0:depth))good|=bit(k);'''))

# Use the other endpoint of the limiting hull in the wide test.
file = DEST/'wide.cpp'
s = file.read_text()
old = '        int i=a.pack;'
assert s.count(old) == 1
s = s.replace(old, '''        X order{};
        for(int j=0;j<3;j++)if(bit(j)&k)for(int l=0;l<=j;l++)++order[l];
        bool apex=false;
        for(int j:I){
            bool ok=true;
            for(unsigned v=a.d&~1u;v;v&=v-1){
                if(per(E[__builtin_ctz(v)],order)[j]<=order[j])ok=false;
            }
            if(ok)apex=true;
        }
        if(!apex)continue;
        int i=a.pack;''')
file.write_text(s)
