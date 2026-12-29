from exact import *
if __name__=='__main__':
    p=filename(1,0)
    pool=sorted(set(loadrows(1,0)+loadrows(0,7)))
    p.write_text(json.dumps(pool,separators=(',',':')))
    print('start',len(pool),flush=True)
    print('result',solve(1,0,250,320000))
