"""Tagesaktuelle Tageskartenpreise (offizielle Ticketshops) und offene Pisten (Schweiz Tourismus).
Ergebnis in live.json. Fällt eine Quelle aus, bleibt der letzte Wert samt Abfragedatum stehen."""
import http.cookiejar,json,os,re,time,urllib.parse,urllib.request
from datetime import datetime,timedelta
from html import unescape
from zoneinfo import ZoneInfo
ZH=ZoneInfo("Europe/Zurich");HIER=os.path.dirname(os.path.abspath(__file__));DATEI=os.path.join(HIER,"live.json")
UA={"User-Agent":"Mozilla/5.0 (compatible; SnowScout)","Accept-Language":"de"}
E,J,K="Erwachsene","Jugendliche","Kinder"
def hole(url,daten=None,kopf={},opener=None):
    if daten is not None and not isinstance(daten,bytes):daten=json.dumps(daten).encode();kopf={"Content-Type":"application/json",**kopf}
    r=urllib.request.Request(url,daten,{**UA,**kopf})
    with (opener.open if opener else urllib.request.urlopen)(r,timeout=40) as a:return a.read().decode()
def js(*a,**k):return json.loads(hole(*a,**k))
def monate(tage):return sorted({(t[:4],t[5:7]) for t in tage})
def adelboden(tage):
    p={}
    for y,m in monate(tage):
        for d in js(f"https://www.adelboden-lenk.ch/de/shop/json/ticket/dates/51393/4344?ticketId=123&year={y}&month={int(m)}")["calendarConfiguration"]["calendar"]["dates"]:
            if not d["disabled"]:
                g=d["priceByPriceGroup"];p[d["date"][:10]]={E:g["4180"]["price"],J:g["4382"]["price"],K:g["4181"]["price"]}
    return p
def aletsch(tage):
    p={}
    for gruppe,name in((E,"adult_lsb"),(J,"junior_lsb"),(K,"child_lsb")):  # lsb: mit Zubringerbahn ab Tal
        for d in js("https://shop.aletscharena.ch/web/proxy/peaksolution/b2c/b2capi/skipass/prices",{"dateFrom":tage[0],"dateTo":tage[-1],"region":"aletsch-arena","duration":"D1","filters":{"reduction":name}}):
            if d["variants"]:p.setdefault(d["date"],{})[gruppe]=min(v["price"]["value"] for v in d["variants"])
    return p
def arosa(tage):
    p={}
    for y,m in monate(tage):
        for d in js(f"https://shop.arosalenzerheide.swiss/ajax/ticket-day-price/127?year={y}&month={int(m)}")["dates"]["dates"]:
            if d["price"]:p[d["date"][:10]]={E:d["price"]}
    return p
def zermatt(tage):
    p={}
    for t in tage:
        d=js(f"https://www.matterhornparadise.ch/de/shop/ticket/pricing?ticketId=1501805&selectedDateStart={t}T00%3A00%3A00")
        c=next((c for c in d.get("priceConfigurations",[]) if not c["upgrades"] and c["insurance"]=="no_insurance"),None)
        if c:
            w={x["id"]:x["price"] for x in c["priceByPriceGroup"]};p[t]={E:w["502338"],J:w["518736"],K:w["502347"]}
        time.sleep(.4)
    return p
def scuol(tage):
    k="rClhMXV26N5riOIMCPn49XxdRzbVeKxvQUttRL0WRFCI47N0eo"
    q="query GetDynamicPrices($productSlug: String!, $fromDate: String!, $nbDays: Int!, $consumerCategoryShortname: String!, $context: RequestContext!) { dynamicPrices(productSlug: $productSlug fromDate: $fromDate nbDays: $nbDays consumerCategoryShortname: $consumerCategoryShortname context: $context) { datesCollection { date price } } }"
    d=js("https://api.eliberty.fr/graphql/get-dynamic-prices",{"operationName":"GetDynamicPrices","variables":{"consumerCategoryShortname":"ADULT","fromDate":tage[0],"nbDays":len(tage),"productSlug":"1-tag-motta-naluns-dp","context":{"cacheVersion":37,"clientId":k,"language":"de"}},"query":q},{"x-client":k})
    return {x["date"][:10]:{E:x["price"]/100} for x in d["data"]["dynamicPrices"][0]["datesCollection"] if x["price"]}
def savognin(tage):
    k={"DW-Source":"desklineweb","DW-SessionId":"C%d"%(time.time()*1000)};b="https://webapi.deskline.net";a,s="ef17832f-6ccf-40ed-9051-a35c2acdbe60","02c65dae-c2bf-430f-8c8e-1a66418135aa"
    bis=(datetime.fromisoformat(tage[-1])+timedelta(1)).strftime("%Y-%m-%d")
    i=js(b+"/searches",{"searchObject":{"searchGeneral":{"dateFrom":tage[0]+"T00:00:00.000","dateTo":bis+"T00:00:00.000"},"searchAddService":{"serviceProviders":[a],"services":[s]}}},k)["id"]
    f=urllib.parse.quote("id,name,bookInfo{date,duration,price}");p={}
    for x in js(f"{b}/savognin/de/addservices/CH1/{a}/services/{s}/searchresults/{i}?filterId=&fields={f}&currency=CHF",None,k)["data"]:
        g=E if x["name"].strip()=="Erwachsen" else J if x["name"].startswith("Jugendlich") else K if x["name"].startswith("Kind (6-15") else None
        for d in x["bookInfo"] if g else []:
            if d["duration"]==1 and d["price"]>0:p.setdefault(d["date"][:10],{})[g]=d["price"]
    return p
def pricenow(produkt,kanal,typen):
    def f(tage):
        p={}
        for gruppe,typ in typen.items():
            form={"attributes":{"duration":"1d"},"allocation":{"kind":"persontype","values":[{"kind":"anonymous","personType":typ,"quantity":1}]}}
            q=urllib.parse.urlencode({"from":tage[0]+"T00:00:00.000+01:00","to":tage[-1]+"T23:59:59.999+01:00","formState":json.dumps(form,separators=(",",":"))})
            for o in js(f"https://api.pricenow.dev/api/booking/products/{produkt}/journey/validities?{q}",None,{"pratiq-api-version":"2025-02-18","pratiq-channel-uuid":kanal,"pratiq-superjson":"true"})["json"]["data"]["options"]:
                a,b=(datetime.fromisoformat(o["value"][x].replace("Z","+00:00")).astimezone(ZH) for x in("from","to"))
                if a.date()==b.date() and o["isAvailable"] and o["price"]["minPrice"]:p.setdefault(a.strftime("%Y-%m-%d"),{})[gruppe]=o["price"]["minPrice"]/100
        return p
    return f
def engadin(tage):
    o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));b="https://booking.engadin.ch"
    h=hole(b+"/de/skitickets/tages--und-mehrtageskarten",opener=o);tk=re.search(r'csrf-token" content="([^"]+)',h)[1]
    d=js(b+"/skitickets/availability",b"pool=13&person_type=8&ticket_type=37",{"X-CSRF-TOKEN":tk,"X-Requested-With":"XMLHttpRequest","Content-Type":"application/x-www-form-urlencoded"},o)
    return {t:{E:float(x["final_price"])} for t,x in d.items() if x["date_from"]==x["date_to"]}
PREISE={"engadin":engadin,"laax":pricenow(1190144,"e3570742-351d-420b-8f86-ab31a1363e10",{E:"adult",J:"teen",K:"child"}),"titlis":pricenow(180000,"dbe49cb5-8c06-498a-901c-fbf65d1166e5",{E:"adult_age20to999"}),"toggenburg":pricenow(110000,"57a22950-c9ed-4a1d-b7e9-a18edccc65a5",{E:"adult",J:"teen",K:"child"}),
"adelboden":adelboden,"aletsch":aletsch,"arosa":arosa,"zermatt":zermatt,"scuol":scuol,"savognin":savognin}
# Kennungen bei snow.myswitzerland.com. In runden Klammern: Teilgebiete, die zusammengezählt werden.
# In eckigen Klammern: Nur eine Kennung zählt, tagsüber jene mit mehr offenen Pisten, abends jene mit dem grösseren Pistennetz.
# Davos: Das Ticket gilt für einen Berg. Jungfrau: Mehrere Orte melden dieselbe Region, oft nicht alle. Glacier: Kennung wechselt.
# Hoch-Ybrig fehlt, dort meldet nur das kleine Oberiberg.
PISTEN={"adelboden":(102,94),"aletsch":183,"andermatt":(125,130),"anzere":145,"arosa":123,"champery":13,"charmey":4,"crans":142,"davos":[379,376],"elm":49,"engadin":65,"titlis":73,"flums":113,"glacier":[188,3000188],"gstaad":227,"jungfrau":[93,91,228],"klewenalp":110,"laax":67,"paccots":151,"leukerbad":83,"leysin":330,"hasliberg":225,"frutt":24,"moleson":76,"obersaxen":64,"pizol":41,"saasfee":176,"savognin":129,"scuol":60,"soerenberg":107,"stoos":19,"toggenburg":203,"verbier":132,"villars":3,"zermatt":170}
def pisten(betrieb):
    r={}
    for s in range(1,9):
        zeilen=re.findall(r'<tr class="FilterGridTable--row" data-related-marker="([^"]*)">(.*?)</tr>',hole(f"https://snow.myswitzerland.com/snow_reports/piste/?p={s}"),re.S)
        if not zeilen:break
        for k,z in zeilen:
            n=re.search(r"(\d+)$",k);w=[unescape(x).strip() for x in re.findall(r'QuickFacts--value">(.*?)</li>',z,re.S)]
            km=next((x for x in w if re.fullmatch(r"[\d.]+/[\d.]+ km",x)),None);an=next((x for x in w if re.fullmatch(r"\d+/\d+",x)),None)
            if n:r[int(n[1])]=([float(v) for v in km[:-3].split("/")] if km else None,[int(v) for v in an.split("/")] if an else None)
        time.sleep(.6)
    if len(r)<100:raise ValueError("Schneebericht unvollständig")
    out={}
    for i,q in PISTEN.items():
        if isinstance(q,list):q=max(q,key=lambda x:r[x][0][0 if betrieb else 1] if r.get(x) and r[x][0] else -1)
        t=[r.get(x) for x in(q if isinstance(q,tuple) else(q,))]
        su=lambda n:[round(sum(x[n][j] for x in t),1) for j in(0,1)] if all(x and x[n] for x in t) else None
        out[i]={"km":su(0),"anlagen":su(1)}
    return out
def laden():
    try:
        with open(DATEI) as f:return json.load(f)
    except FileNotFoundError:return{"preise":{},"pisten":{}}
def erneuern(tage):
    """tage: fortlaufende Liste JJJJ-MM-TT. Gibt (Stand, Liste der Ausfälle) zurück."""
    L=laden();jetzt=datetime.now(ZH);weg=[]
    for i,f in PREISE.items():
        try:
            p={t:v for t,v in f(tage).items() if t in tage and v.get(E) and all(5<=x<=250 for x in v.values())}
            if not p:raise ValueError("keine Preise")
            neu={"am":jetzt.strftime("%Y-%m-%d"),"tage":p};alt=L["preise"].get(i)
            # Viele Shops verkaufen heute nicht mehr. Dann bleibt der zuletzt gesehene Preis für heute, mit seinem Datum.
            if tage[0] not in p and alt and tage[0] in alt["tage"]:p[tage[0]]=alt["tage"][tage[0]];neu["aelter"]={tage[0]:alt.get("aelter",{}).get(tage[0],alt["am"])}
            L["preise"][i]=neu
        except Exception as e:weg.append(f"{i}: {type(e).__name__} {e}"[:120])
    # Viele Gebiete melden live, also abends und nachts fast alles geschlossen. Nur Werte aus dem Tagesbetrieb zählen.
    betrieb=9<=jetzt.hour<15
    if betrieb or not L["pisten"]:
        try:L["pisten"]={"am":jetzt.isoformat(timespec="minutes"),"betrieb":betrieb,"gebiete":pisten(betrieb)}
        except Exception as e:weg.append(f"pisten: {type(e).__name__} {e}"[:120])
    with open(DATEI,"w") as f:json.dump(L,f,ensure_ascii=False,indent=0)
    return L,weg
