from cost import F, historical,json,HERE

def coeff(w):
    return w['proof']['grade_cost'],w['proof']['opening_cost']


def explore(p):
    big=int(p.grade.sum())+1
    lo=p.solve(0)
    hi=p.solve(big)
    found={F(0):lo,F(big):hi}
    def search(left,right):
        a,b=coeff(left)
        c,d=coeff(right)
        if b==d:
            assert a==c
            return
        s=F(c-a,b-d)
        if s in found:
            return
        w=p.solve(s)
        found[s]=w
        e,f=coeff(w)
        if e+s*f<a+s*b:
            search(left,w)
            search(w,right)
        else:
            assert e+s*f==a+s*b
    search(lo,hi)
    return found


def breaks(a,b):
    return F(b[0]-a[0],a[1]-b[1])


def support(points):
    """Discard lines that are useful at most at a tie."""
    hull=[]
    for a,b in sorted(points,key=lambda t:(-t[1],t[0])):
        if hull and b==hull[-1][1]:
            continue
        while hull and (a<=hull[-1][0] or
                        (len(hull)>=2 and breaks(hull[-2],hull[-1])>=breaks(hull[-1],(a,b)))):
            hull.pop()
        hull.append((a,b))
    return hull


def build(p):
    found=explore(p)
    points={coeff(w):w for w in found.values()}
    hull=support(points)
    out={'segments':[],'bounds':[]}
    endpoints=[F(0)]+[breaks(a,b) for a,b in zip(hull,hull[1:])]+[max(found)]
    for (g,c),s in zip(hull,endpoints):
        witness=points[g,c]
        bitmap=sum(1<<i for i in witness['cells'])
        out['segments'].append(dict(start=str(s),grades=g,opening=c,
                             ids=witness['proof']['issues'],bitmap=hex(bitmap)))
    for s in endpoints:
        w=found[s]
        v={'scale':str(s),'prices':w['prices']}
        if not w['proof']['exact']:
            # A split selected after finding a fractional LP at this breakpoint.
            assert s==F(13,2)
            v=dict(scale=str(s),split=295,prices=[p.prices(s,(295,k)) for k in (0,1)])
        out['bounds'].append(v)
    verify(p,out)
    return out


def verify(p,out):
    """Check the entire curve without running any optimizer."""
    bounds=out['bounds']
    segments=out['segments']
    assert len(bounds)==len(segments)+1
    grid=list(map(lambda v:F(v['scale']),bounds))
    assert grid[0]==0 and grid[-1]>int(p.grade.sum())
    for i,(segment,v,w) in enumerate(zip(segments,bounds,bounds[1:])):
        assert F(segment['start'])==grid[i]<grid[i+1]
        bitmap=int(segment['bitmap'],16)
        assert 0<bitmap < 1<<len(p.grade)
        cells=[j for j in range(bitmap.bit_length()) if (bitmap>>j)&1]
        for b in (v,w):
            split='split' in b
            for k in range(2 if split else 1):
                cert=dict(cells=cells,scale=b['scale'],prices=b['prices'][k] if split else b['prices'])
                val=p.verify(cert,(b['split'],k) if split else None)
                assert val['exact'] and val['grades']==1013
                assert (val['grade_cost'],val['opening_cost'],val['issues'])==(
                    segment['grades'],segment['opening'],segment['ids'])
    return len(segments)


if __name__=='__main__':
    p=historical()
    curve=build(p)
    print([(r['start'],r['grades'],r['opening'],r['ids']) for r in curve['segments']])
    (HERE/'curve.json').write_text(json.dumps(curve,separators=(',',':'))+'\n')
