"""Holt Wetter (MeteoSchweiz), Schneelage (SLF), Tageskartenpreise und offene Pisten (live.py) und schreibt data.json. Aufruf: python3 update.py"""
import csv,io,json,math,os,sys,urllib.request
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gebiete import G,STAND,STAND_ISO,tagespreis
from live import erneuern
from lawine import lawinen
ZH=ZoneInfo("Europe/Zurich");MCH="https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-local-forecasting"
META="https://data.geo.admin.ch/ch.meteoschweiz.ogd-local-forecasting/ogd-local-forecasting_meta_point.csv";SLF="https://measurement-api.slf.ch/public/api/imis"
# Prognosepunkte (Typ,Nummer) von Hand gewählt: Die Sonnenstunden von MeteoSchweiz rechnen den
# Schatten der Berge ein, der nächste Punkt läge oft den ganzen Winter im Schatten.
_P=("adelboden 1,63 aletsch 3,1127 andermatt 1,60 anzere 1,10107 arosa 1,1 champery 1,19999 charmey 3,1151 crans 3,526 davos 1,73 elm 3,553 engadin 1,20431 titlis 3,509 flums 2,889800 glacier 1,856 gstaad 3,627 ybrig 3,600 jungfrau 2,382301 klewenalp 3,1022 laax 1,847 paccots 2,161900 leukerbad 2,395400 leysin 3,1113 hasliberg 2,608400 frutt 2,606800 moleson 1,38 obersaxen 2,713400 pizol 3,708 saasfee 3,561 savognin 1,862 scuol 1,863 soerenberg 2,617400 stoos 2,643300 toggenburg 3,1009 verbier 1,864 villars 3,1143 zermatt 1,866").split()
PUNKT={a:tuple(b.split(",")) for a,b in zip(_P[::2],_P[1::2])}
def get(u):return urllib.request.urlopen(u,timeout=180)
def js(u):return json.load(get(u))
def dist(a,b,c,d):return math.hypot((a-c)*111.2,(b-d)*111.2*math.cos(math.radians(a)))
def lauf():
    now=datetime.now(timezone.utc)
    for back in(0,1):
        tag=(now-timedelta(days=back)).strftime("%Y%m%d")
        try:a=js(f"{MCH}/items/{tag}-ch")["assets"]
        except urllib.error.HTTPError:continue
        by={}
        for k,v in a.items():
            p=k.split(".")
            if len(p)==5:by.setdefault(p[2],{})[p[3]]=v["href"]
        for r in sorted(by,reverse=True):
            if {"sre000h0","fu3010h1","tre200px","rre150h0","tre200h0","nprolohs","npromths","nprohihs"}<=set(by[r]):return r,by[r]
    raise SystemExit("Keine MeteoSchweiz-Prognose gefunden")
def rows(u):
    r=csv.reader(io.TextIOWrapper(get(u),encoding="latin1"),delimiter=";");next(r);return r
pts=[r for r in csv.DictReader(io.TextIOWrapper(get(META),encoding="latin1"),delimiter=";") if r["point_height_masl"]]
xy=lambda r:(float(r["point_coordinates_wgs84_lat"]),float(r["point_coordinates_wgs84_lon"]))
stat=[s for s in js(SLF+"/stations") if s["type"]=="SNOW_FLAT"]
grenze=(datetime.now(timezone.utc)-timedelta(days=2)).strftime("%Y-%m-%d");snow={}
for x in js(SLF+"/daily-snow"):
    if x["HS"] is not None and x["measure_date"][:10]>=grenze and x["measure_date"]>snow.get(x["station_code"],{}).get("measure_date",""):snow[x["station_code"]]=x
wahl={}
for g in G:
    i,la,lo,h=g[0],*g[3:6]
    p=next((r for r in pts if (r["point_type_id"],r["point_id"])==PUNKT.get(i)),None) or min(pts,key=lambda r:dist(la,lo,*xy(r))+abs(float(r["point_height_masl"])-h)/100)
    c=[s for s in stat if s["code"] in snow]
    wahl[i]=(p,min(c,key=lambda s:dist(la,lo,s["lat"],s["lon"])+abs(s["elevation"]-h)/150) if c else None)
ids={(p["point_type_id"],p["point_id"]) for p,_ in wahl.values()}
run,url=lauf();W={}
# Alle Dateien gleichzeitig holen, dann der Reihe nach auswerten
from concurrent.futures import ThreadPoolExecutor
PAR=("sre000h0","fu3010h1","tre200px","rre150h0","tre200h0","nprolohs","npromths","nprohihs")
with ThreadPoolExecutor(8) as pool:roh=dict(zip(PAR,pool.map(lambda x:get(url[x]).read(),PAR)))
def werte(par):
    r=csv.reader(io.StringIO(roh.pop(par).decode("latin1")),delimiter=";");next(r);return r
def add(k,tag,f,v,op):
    d=W.setdefault(k,{}).setdefault(tag,{});d[f]=op(d[f],v) if f in d else v
for par,f,op in(("sre000h0","sonne",lambda a,b:a+b),("fu3010h1","boe",max)):
    for pid,typ,t,v in werte(par):
        if (typ,pid) in ids and v:
            # Stundenwerte gelten für die vorangehende Stunde: 9 bis 16 Uhr heisst 8 bis 16 Uhr
            l=datetime.strptime(t,"%Y%m%d%H%M").replace(tzinfo=timezone.utc).astimezone(ZH)
            if 9<=l.hour<=16:
                add((typ,pid),l.strftime("%Y-%m-%d"),f,float(v),op)
                if f=="sonne":add((typ,pid),l.strftime("%Y-%m-%d"),"n",1,lambda a,b:a+b)
for pid,typ,t,v in werte("tre200px"):
    if (typ,pid) in ids and v:add((typ,pid),f"{t[:4]}-{t[4:6]}-{t[6:8]}","tmax",float(v),max)
# Stundenwerte für Wettertext und Neuschnee: H[Grösse][Punkt][Stundenende in UTC]
H={}
for par in("rre150h0","tre200h0","nprolohs","npromths","nprohihs"):
    h=H[par]={}
    for pid,typ,t,v in werte(par):
        if (typ,pid) in ids and v:h.setdefault((typ,pid),{})[datetime.strptime(t,"%Y%m%d%H%M").replace(tzinfo=timezone.utc)]=float(v)
def stunden(k,tag,von,bis):
    a=datetime.strptime(tag,"%Y-%m-%d").replace(tzinfo=ZH);return[(a+timedelta(hours=n)).astimezone(timezone.utc) for n in range(von,bis+1)]
def verlauf(p,hoehe,tag):
    """Bewölkung (0 bis 1) und Niederschlag je Tagesabschnitt (8-11, 11-14, 14-16 Uhr), dazu Neuschnee seit 16 Uhr am Vortag."""
    k=(p["point_type_id"],p["point_id"]);R,Te,L,M,Ho=(H[x].get(k,{}) for x in("rre150h0","tre200h0","nprolohs","npromths","nprohihs"))
    wolken=[];nass=[]
    for von,bis in((9,11),(12,14),(15,16)):
        st=[x for x in stunden(k,tag,von,bis) if x in R and x in L and x in M and x in Ho]
        if not st:return None
        # Hohe Schleierwolken zählen nur teilweise
        wolken.append(round(sum(1-(1-L[x])*(1-M[x])*(1-.4*Ho[x]) for x in st)/len(st),2));nass.append(round(sum(R[x] for x in st),1))
    # Schnee, wenn es auf Höhe des Skigebiets höchstens 1 Grad ist; 1 mm Niederschlag gibt rund 1 cm Neuschnee
    kalt=lambda x:Te.get(x,9)+(float(p["point_height_masl"])-hoehe)*.0065<=1
    tagst=[x for x in stunden(k,tag,9,16) if R.get(x,0)>=.1]
    return{"wolken":wolken,"nass":nass,"mm":round(sum(nass),1),"regen":bool(tagst) and sum(kalt(x) for x in tagst)*2<len(tagst),"neu":round(sum(R[x] for x in stunden(k,tag,-7,16) if x in R and kalt(x)))}
heute=datetime.now(ZH)
woche=[(heute+timedelta(days=n)).strftime("%Y-%m-%d") for n in range(8)]
ziel=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","app","data.json")
try:
    with open(ziel) as f:vorher={g["id"]:g.get("lawine") for g in json.load(f)["gebiete"]}
except (OSError,ValueError):vorher={}
law,lawweg=lawinen(vorher)
live,weg=erneuern(woche);PI=live["pisten"]
out=[]
for g in G:
    p,s=wahl[g[0]];sn=snow[s["code"]] if s else None
    tage={t:{"sonne":round(d["sonne"]/60,1),"boe":round(d["boe"]),"tmax":round(d["tmax"]),**v} for t,d in sorted(W.get((p["point_type_id"],p["point_id"]),{}).items()) if t in woche and d.get("n")==8 and {"boe","tmax"}<=set(d) and (v:=verlauf(p,g[5],t))}
    if not tage:raise SystemExit("Keine Prognose für "+g[1])
    lp=live["preise"].get(g[0],{})
    for t in tage:
        neu=lp.get("tage",{}).get(t);tage[t]["preis"],tage[t]["preisstand"]=tagespreis(g,t,neu)
        if tage[t]["preisstand"]=="tag":tage[t]["preisam"]=lp.get("aelter",{}).get(t,lp["am"]) if neu else STAND_ISO;tage[t]["anteilig"]="Jugendliche" not in (neu or {})
    out.append({"id":g[0],"name":g[1],"kt":g[2],"web":g[6],"preisart":g[8],"quelle":g[9],"pisten":PI["gebiete"].get(g[0]),"notiz":g[10],"lawine":law.get(g[0]),
      "punkt":f'{p["point_name"].strip()}, {round(float(p["point_height_masl"]))} m',"tage":tage,
      "schnee":sn and {"hs":round(sn["HS"]),"neu":round(sn["HN_1D"] or 0),"datum":sn["measure_date"][:10],"station":f'{s["label"]}, {round(s["elevation"])} m',"km":round(dist(g[3],g[4],s["lat"],s["lon"]))}})
lf=datetime.strptime(run,"%Y%m%d%H%M").replace(tzinfo=timezone.utc)
with open(ziel,"w") as f:f.write('{"prognose":%s,"preise":%s,"pistenam":%s,"pistenbetrieb":%s,"gebiete":[\n%s\n]}\n'%(json.dumps(lf.isoformat()),json.dumps(STAND),json.dumps(PI["am"]),json.dumps(PI["betrieb"]),",\n".join(json.dumps(x,ensure_ascii=False) for x in out)))
print("Lauf",run,"|",len(out),"Gebiete |",min(len(x["tage"]) for x in out),"Tage mindestens | ohne Schnee:",[x["id"] for x in out if not x["schnee"]])
print("Preis- und Pistenabruf ausgefallen, letzter Stand bleibt:",weg or "nichts","|",lawweg or f"Lawinenbulletin für {sum(bool(x) for x in law.values())} Gebiete")
