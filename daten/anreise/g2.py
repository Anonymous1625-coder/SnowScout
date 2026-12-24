"""Fahrzeiten im Auto von jedem Schweizer Ort zu den Talstationen, Winterzustand. Quellen: swissTLMRegio, Ortschaftenverzeichnis (swisstopo).

Einmal gerechnet, Ergebnis ist orte.json der App. Erwartet unter /tmp/geo: dieses Skript, g1.py, gebiete_ids.py sowie die entpackten
Downloads reg/swissTLMRegio_Product_LV95.gpkg und plz/ (CSV, LV95) von data.geo.admin.ch. Braucht numpy, scipy, shapely, pyproj."""
import sys,csv,json,math,glob,time
sys.path.insert(0,"/tmp/geo")
import numpy as np,shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from pyproj import Transformer
from g1 import c
T=Transformer.from_crs(4326,2056,always_xy=True)
def lv(la,lo):return T.transform(lo,la)
rows=c.execute("select geom,objval,hibernban,alttransit,underconst from tlmregio_transportation_road where objval not in('Fussweg','Fahrstraes')").fetchall()
def wkb(b):return b[8+[0,32,48,48,64][(b[3]>>1)&7]:]
L=shapely.from_wkb([wkb(r[0]) for r in rows]);L=shapely.force_2d(L)
B=shapely.force_2d(shapely.from_wkb([wkb(r[0]) for r in c.execute("select geom from tlmregio_miscellaneous_buildupp")]))
print("Siedlung",shapely.get_type_id(B[:3]))
tr=shapely.STRtree(B);mid=shapely.line_interpolate_point(L,[.25,.5,.75][1],normalized=True)
inn=np.zeros(len(L))
for f in(.1,.3,.5,.7,.9):
    q=tr.query(shapely.line_interpolate_point(L,f,normalized=True),predicate="intersects" if shapely.get_type_id(B[0])==3 else "dwithin",distance=None if shapely.get_type_id(B[0])==3 else 300);inn[np.unique(q[0])]+=.2
V={"Autobahn":(113,98),"Autob_Ri":(113,98),"Autostr":(85,72),"HauptStrAB6":(66,38),"HauptStrAB4":(56,34),"VerbindStr6":(60,36),"VerbindStr4":(50,32),"NebenStr6":(50,32),"NebenStr3":(38,27),"Fahrstraes":(20,18),
 "Autobahn_Rampe":(55,50),"Autostr_Rampe":(50,45),"Autob_Ri_Rampe":(55,50),"HauptStrAB_Rampe":(45,35),"VerbindStr_Rampe":(40,32),"NebenStr_Rampe":(35,28)}
co,ix=shapely.get_coordinates(L,return_index=True);st=np.r_[0,np.flatnonzero(np.diff(ix))+1];en=np.r_[st[1:]-1,len(co)-1]
le=shapely.length(L)
# Kurvigkeit: Richtungsänderung je km bremst auf Bergstrassen
d=np.diff(co,axis=0);a=np.arctan2(d[:,1],d[:,0]);da=np.abs((np.diff(a)+np.pi)%(2*np.pi)-np.pi);ok=(ix[:-2]==ix[2:]);turn=np.bincount(ix[1:-1][ok],da[ok],len(L))/np.maximum(le/1000,.2)
vo=np.array([V[r[1]] for r in rows],float);v=vo[:,0]*(1-inn)+vo[:,1]*inn
slow=np.array([not r[1].startswith("Autob") for r in rows]);v=np.where(slow,v/(1+.045*np.clip(turn-2,0,12)),v)
use=np.array([r[2]!="True" and r[3]!="True" and r[4]==0 for r in rows])
K={};P=[]
def key(p):
    k=(round(p[0]),round(p[1]))
    if k not in K:K[k]=len(P);P.append(k)
    return K[k]
s=np.array([key(co[i]) for i in st]);t=np.array([key(co[i]) for i in en]);P=np.array(P,float);w=le*1.09/1000/v*60
s,t,w,major=s[use],t[use],w[use],np.array([r[1]!="Fahrstraes" for r in rows])[use]
# Autoverlad: Fahrt und mittlere Wartezeit
main=np.unique(np.r_[s[major],t[major]])
def comps():
    from scipy.sparse.csgraph import connected_components
    n,l=connected_components(csr_matrix((np.ones(len(s)),(s,t)),(len(P),len(P))),False);return l==np.bincount(l).argmax()
gut=comps();main=main[gut[main]];tree=cKDTree(P[main])
def nah(xy):q,i=tree.query(xy);return q,main[i]
for n,a1,b1,m in(("Vereina",(46.862,9.895),(46.772,10.113),36),("Lötschberg",(46.497,7.673),(46.369,7.756),32),("Furka",(46.598,8.503),(46.532,8.349),42)):
    (qa,i),(qb,j)=nah(lv(*a1)),nah(lv(*b1));print(n,round(qa),round(qb));s=np.r_[s,i];t=np.r_[t,j];w=np.r_[w,m]
# kürzeste Zeit bei mehreren Strassen zwischen denselben Knoten
lo,hi=np.minimum(s,t),np.maximum(s,t);o=np.lexsort((w,hi,lo));lo,hi,w=lo[o],hi[o],w[o];f=np.r_[True,(np.diff(lo)!=0)|(np.diff(hi)!=0)]
Gr=csr_matrix((np.maximum(w[f],.001),(lo[f],hi[f])),(len(P),len(P)))
Z={"adelboden":[(46.492,7.558),(46.459,7.443)],"aletsch":[(46.371,8.076),(46.357,8.045),(46.402,8.135)],"andermatt":[(46.636,8.594),(46.681,8.775),(46.704,8.853)],"anzere":[(46.296,7.397)],
"arosa":[(46.783,9.68),(46.728,9.557),(46.78,9.54)],"champery":[(46.178,6.87)],"charmey":[(46.62,7.166)],"crans":[(46.311,7.48)],"davos":[(46.807,9.838),(46.869,9.881)],"elm":[(46.918,9.17)],
"engadin":[(46.49,9.838),(46.51,9.86)],"titlis":[(46.819,8.402)],"flums":[(47.092,9.283),(47.115,9.255)],"glacier":[(46.354,7.205)],"gstaad":[(46.475,7.286),(46.555,7.375)],"ybrig":[(47.021,8.808)],
"jungfrau":[(46.625,8.03),(46.598,7.908)],"klewenalp":[(46.967,8.475)],"laax":[(46.836,9.283),(46.821,9.265)],"paccots":[(46.522,6.947)],"leukerbad":[(46.38,7.627)],"leysin":[(46.342,7.013),(46.397,7.1)],
"hasliberg":[(46.727,8.187),(46.742,8.2)],"frutt":[(46.803,8.279)],"moleson":[(46.567,7.037)],"obersaxen":[(46.747,9.1)],"pizol":[(47.033,9.431),(47.0,9.503)],"saasfee":[(46.111,7.933)],"savognin":[(46.597,9.598)],
"scuol":[(46.797,10.285)],"soerenberg":[(46.822,8.035)],"stoos":[(46.988,8.671),(46.982,8.617)],"toggenburg":[(47.195,9.312)],"verbier":[(46.08,7.21),(46.097,7.228),(46.185,7.303)],"villars":[(46.3,7.055)],"zermatt":[(46.067,7.778)]}
from gebiete_ids import IDS
ort=[r for r in csv.DictReader(open(glob.glob("/tmp/geo/plz/*/*.csv")[0],encoding="utf-8-sig"),delimiter=";")]
O=np.array([(float(r["E"]),float(r["N"])) for r in ort]);q,on=tree.query(O);on=main[on];zu=q*1.3/1000/28*60
A=np.zeros((len(ort),len(IDS)))
for k,i in enumerate(IDS):
    n=[];
    for p in Z[i]:
        dd,j=nah(lv(*p));n.append(j)
        if dd>400:print("weit",i,p,round(dd))
    D=dijkstra(Gr,False,n,min_only=True);A[:,k]=D[on]+zu+7+(20 if i=="zermatt" else 0)
np.save("/tmp/geo/A.npy",A)
json.dump([(r["Ortschaftsname"],r["PLZ4"],r["Zusatzziffer"],r["Kantonskürzel"],r["Gemeindename"],r["Adressenanteil"],r["Sprache"]) for r in ort],open("/tmp/geo/ort.json","w"))
print("unerreichbar",np.isinf(A).sum(),"max",A[np.isfinite(A)].max(),"Zubringer max km",q.max()/1000)
if __name__=="__main__":
    f=lambda n,g:A[next(x for x,r in enumerate(ort) if r["PLZ4"]==n),IDS.index(g)]
    # Vergleichswerte: übliche Fahrzeiten ohne Stau (Minuten)
    for n,g,soll in(("8001","davos",110),("8001","laax",100),("8001","engadin",155),("8001","scuol",140),("8001","flums",60),("8001","titlis",70),("8001","ybrig",50),("8001","zermatt",215),("8001","arosa",105),("3011","adelboden",70),("3011","jungfrau",62),("3011","gstaad",75),("3011","zermatt",150),("4051","titlis",90),("4051","adelboden",110),("6003","titlis",35),("6003","andermatt",65),("6003","soerenberg",50),("1201","verbier",105),("1201","champery",80),("1003","villars",50),("1003","verbier",75),("1003","crans",85),("6900","andermatt",85),("9000","toggenburg",55),("9000","davos",80),("9000","flums",55),("7000","arosa",30),("7000","engadin",75),("7000","savognin",40)):
        x=f(n,g);print(n,g,round(x),soll,f"{x/soll-1:+.0%}")
    # Datei für die App: je Ort 36 Zeichen, Zeichen-Code 40 + Minuten/5
    best={}
    for x,r in enumerate(ort):
        k=(r["Ortschaftsname"],r["PLZ4"]);p=float(r["Adressenanteil"].split()[0] or 0)
        if k not in best or p>best[k][0]:best[k]=(p,x)
    z=[]
    for (n,p),(_,x) in sorted(best.items(),key=lambda e:(e[0][0].lower(),e[0][1])):
        m="".join(chr(q if q<92 else q+1) for q in(40+max(1,int(round(v/5))) for v in A[x]))
        z.append(f'{n}|{p}|{ort[x]["Kantonskürzel"] or "FL"}|{m}')
    json.dump({"ids":IDS,"orte":z},open("/tmp/geo/orte.json","w"),ensure_ascii=False,separators=(",",":"))
    print(len(z),max(ord(ch) for q in z for ch in q.split("|")[3]))
