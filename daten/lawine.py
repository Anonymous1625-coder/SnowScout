"""Lawinenlage je Skigebiet aus dem offiziellen Bulletin des SLF (CC BY 4.0, www.slf.ch)."""
import json,re,html,urllib.request
from datetime import datetime,timezone
from gebiete import G
URL="https://aws.slf.ch/api/bulletin/caaml/de/json"
# Warnregionen, in denen das Skigebiet liegt (von Hand geprüft anhand der Regionsgrenzen und Bergstationen)
REGION={"adelboden":[1226,1224,1225],"aletsch":[4214],"andermatt":[2223,2224,5211],"anzere":[4121],"arosa":[5122,5221],"champery":[1312],
"charmey":[1121],"crans":[4121],"davos":[5123,5122,5111,5231],"elm":[3113],"engadin":[7114,7111,7112],"titlis":[2122,1246],"flums":[3223],
"glacier":[1114,1223],"gstaad":[1222,1112],"ybrig":[2132],"jungfrau":[1242,1233,1234],"klewenalp":[2124],"laax":[5124,3113],"paccots":[1111],
"leukerbad":[4211],"leysin":[1113],"hasliberg":[1244],"frutt":[2123],"moleson":[1121],"obersaxen":[5214],"pizol":[3224],"saasfee":[4223],
"savognin":[5232],"scuol":[7124],"soerenberg":[2121,1213,1241],"stoos":[2133],"toggenburg":[3222],"verbier":[4115],"villars":[1114],"zermatt":[4222,4224]}
STUFE={"low":1,"moderate":2,"considerable":3,"high":4,"very_high":5}
PROBLEM={"new_snow":"Neuschnee","wind_slab":"Triebschnee","persistent_weak_layers":"Altschnee","wet_snow":"Nassschnee","gliding_snow":"Gleitschnee","cornices":"Wechten","favourable_situation":"Günstige Situation"}
klar=lambda s:re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s or ""))).strip()
def eine(b):
    """Ein Bulletin: höchste Stufe je Tag (gültiger Tag und offizielle Tendenz) und die Texte dazu."""
    bis=b["validTime"]["endTime"];tag=bis[:10]
    r=[STUFE[d["mainValue"]] for d in b.get("dangerRatings",[]) if d["mainValue"] in STUFE]
    if not r:return None
    tage={tag:max(r)}
    for e in b.get("customData",{}).get("CH",{}).get("dangerRatingEvolution",[]):
        w=e.get("dangerRating",{}).get("mainValue")
        if e["date"]>tag and w in STUFE:tage[e["date"]]=STUFE[w]
    texte={}
    for p in b.get("avalancheProblems",[]):
        t=texte.setdefault(klar(p.get("comment")),{"art":[],"kern":klar(p.get("customData",{}).get("CH",{}).get("coreZoneText"))})
        n=PROBLEM.get(p["problemType"])
        if n and n not in t["art"]:t["art"].append(n)
    return{"tage":tage,"tag":tag,"bis":bis,"texte":[{**v,"text":k} for k,v in texte.items() if k or v["kern"]]}
def lawinen(alt):
    """Lawinenlage je Gebiet. Bei Ausfall bleibt der letzte Stand (alt); die App zeigt ihn nur, solange er gültig ist."""
    try:
        with urllib.request.urlopen(URL,timeout=60) as f:B=json.load(f)["bulletins"]
        R={}
        for b in B:
            e=eine(b)
            for r in b["regions"]:
                if e:R[r["regionID"]]={**e,"region":r["name"]}
        out={}
        for g in G:
            l=[R[f"CH-{n}"] for n in REGION[g[0]] if f"CH-{n}" in R]
            if not l:out[g[0]]=None;continue
            t=l[0]["tag"];h=max(l,key=lambda x:x["tage"][t])
            tage={d:[min(w),max(w)] for d in h["tage"] if len(w:=[x["tage"][d] for x in l if d in x["tage"]])==len(l)}
            out[g[0]]={"tag":t,"bis":h["bis"],"region":h["region"],"tage":tage,"texte":h["texte"]}
        return out,None
    except Exception as e:return alt,f"Lawinenbulletin: {type(e).__name__}"
