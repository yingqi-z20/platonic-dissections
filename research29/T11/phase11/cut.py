from faces import *
def run(i,j,w,tag='r34',ww=85):
    t,H=faces(ww,tag,'phase11/cert')
    assert i<j and w>=ww+10
    E=Edge(t,H,i,j,w)
    assert E.deficit(0)%11==0
    E.write(0)
if __name__=='__main__':run(*map(int,sys.argv[1:4]))
