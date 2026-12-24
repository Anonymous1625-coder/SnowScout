import sqlite3,struct,collections
c=sqlite3.connect("/tmp/geo/reg/swissTLMRegio_Product_LV95.gpkg")
#print(c.execute("select objval,med,count(*) from tlmregio_transportation_road group by 1,2 order by 3 desc").fetchall())
def geom(b):
    fl=b[3];env=[0,32,48,48,64][(fl>>1)&7];o=8+env;e="<" if b[o] else ">"
    ty=struct.unpack_from(e+"I",b,o+1)[0];o+=5;d=2
    if ty>=3000:d=4
    elif ty>=1000:d=3 if ty<3000 else 4
    base=ty%1000
    def line(o):
        n=struct.unpack_from(e+"I",b,o)[0];o+=4;v=struct.unpack_from(e+f"{n*d}d",b,o);return[(v[i*d],v[i*d+1]) for i in range(n)],o+8*n*d
    if base==2:return[line(o)[0]]
    if base==5:
        n=struct.unpack_from(e+"I",b,o)[0];o+=4;r=[]
        for _ in range(n):l,o=line(o+5);r.append(l)
        return r
    if base==1:return struct.unpack_from(e+"2d",b,o)
    raise ValueError(ty)
if __name__=="__main__":
    for r in c.execute("select geom,objval,namn,alttransit,hibernban,toll,underconst from tlmregio_transportation_road where alttransit='True'"):
        g=geom(r[0]);print([round(x) for x in g[0][0]+g[-1][-1]],r[1:])
    print(c.execute("select objval,count(*) from tlmregio_transportation_ship group by 1").fetchall())
    E0=[r for r in c.execute("select geom,objval,hibernban from tlmregio_transportation_road")]
    d=collections.Counter()
    for g,_,_ in E0:
        for l in geom(g):
            for p in(l[0],l[-1]):d[round(p[0]),round(p[1])]+=1
    print("Knoten",len(d),collections.Counter(d.values()))
    print(collections.Counter(len(geom(g)) for g,_,_ in E0))
    print(c.execute("select objval,count(*) from tlmregio_miscellaneous_buildupp group by 1").fetchall())
