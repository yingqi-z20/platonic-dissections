from pathlib import Path

D = Path(__file__).resolve().parent


def augment(folder):
    s = (
        (folder / "deeper.hpp")
        .read_text()
        .replace("#include <ctime>", '#include "poly.hpp"\n#include <ctime>')
    )
    s = s.replace(
        "       if(depth<=0||work>=budget)return true;",
        """       Cone cone(k);
       for(int x:storage) if(x>=0 && !cone.cut(forms[x],state[x]))return false;
       for(int x:perm) if(state[x]<0){
           int v=cone.known(forms[x]);if(v>=0&&!bound(x,v))return false;
       }
       if(!geoq.empty())return dfs(t,depth,budget,next);
       if(depth<=0||work>=budget)return true;""",
    )
    assert "Cone cone(k)" in s
    (folder / "clip.hpp").write_text(s)
    (folder / "clip.cpp").write_text(
        (folder / "deeper.cpp").read_text().replace("deeper.hpp", "clip.hpp")
    )


if __name__ == "__main__":
    augment(D)
