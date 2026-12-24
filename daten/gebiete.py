"""Skigebiete und Ticketpreise, abgefragt am 24.12.2026 auf den offiziellen Websites der Bergbahnen."""
STAND="24.12.2026";STAND_ISO="2026-12-24"
BASISTAG="2027-01-23"
# id, Name, Kanton, lat, lon, Höhe Skigebiet, Website,
# Preise als [ab Alter, CHF, Gruppe]; bei Preisart "tag" gelten sie für den BASISTAG,
# Preisart: "fix" = offizieller Tarif, "tag" = Onlinepreis ändert sich täglich, "offen" = nicht offiziell bestätigt
# Preisseite, Hinweis
G=[
("adelboden", "Adelboden-Lenk", "BE", 46.45, 7.5, 1900, "www.adelboden-lenk.ch", [[0, 0, "gratis"], [6, 27, "Kinder"], [16, 47, "Jugendliche"], [20, 67, "Erwachsene"]], "tag", "https://www.adelboden-lenk.ch/de/Shop/Ticketuebersicht/1-tag-adelboden-lenk_ticket_51393", "Kinder bis 15 fahren samstags gratis, wenn ein Erwachsener mit Tageskarte dabei ist."),
("aletsch", "Aletsch Arena", "VS", 46.39, 8.07, 2200, "www.aletscharena.ch", [[0, 0, "gratis"], [6, 32, "Kinder"], [16, 55, "Jugendliche"], [20, 64, "Erwachsene"]], "tag", "https://shop.aletscharena.ch/de/products/skipass", "Mit Zubringerbahn ab dem Tal. Unter 16 samstags gratis mit Onlineticket auf dem SwissPass."),
("andermatt", "Andermatt-Sedrun-Disentis", "UR", 46.65, 8.65, 2100, "www.andermatt-sedrun-disentis.ch", [[0, 0, "gratis"], [6, 46, "Kinder"], [16, 65, "Jugendliche"], [21, 92, "Erwachsene"], [65, 83, "Senioren"]], "fix", "https://www.andermatt-sedrun-disentis.ch/en/stories/buy-skipass", "Preis online bis zum Vorabend. Am Skitag selbst zahlen Erwachsene 96 Franken, in der Hochsaison 99."),
("anzere", "Anzère", "VS", 46.31, 7.4, 2000, "www.anzere.ch", [[0, 0, "gratis"], [6, 42, "Kinder"], [16, 46, "Jugendliche"], [26, 72, "Erwachsene"], [65, 63, "Senioren"]], "fix", "https://www.anzere.ch/fr/dates-d-ouverture-tarifs-horaires-d-hiver-2066", ""),
("arosa", "Arosa Lenzerheide", "GR", 46.75, 9.62, 2300, "arosalenzerheide.swiss", [[0, 0, "gratis"], [6, 23, "Kinder"], [13, 44, "Jugendliche"], [18, 61, "Junge Erwachsene"], [27, 69, "Erwachsene"]], "tag", "https://shop.arosalenzerheide.swiss/de/ticketuebersicht/1-tagesticket-ski_ticket_127", ""),
("champery", "Champéry (Portes du Soleil)", "VS", 46.18, 6.83, 1900, "www.regiondentsdumidi.ch", [[0, 0, "gratis"], [5, 56, "Kinder"], [16, 68, "Jugendliche"], [26, 75, "Erwachsene"], [65, 68, "Senioren"], [75, 28, "Senioren"]], "fix", "https://www.skipass-pds-ch.ch/fr/tarifs", "Gilt für die ganzen Portes du Soleil."),
("charmey", "Charmey", "FR", 46.63, 7.2, 1600, "www.charmey.ch", [[0, 0, "gratis"], [6, 31, "Kinder"], [16, 39, "Jugendliche"], [25, 50, "Erwachsene"], [64, 47, "Senioren"]], "fix", "https://www.charmey.ch/en/useful-informations/", ""),
("crans", "Crans-Montana", "VS", 46.33, 7.48, 2200, "www.crans-montana.ch", [[0, 0, "gratis"], [6, 53, "Kinder"], [16, 73, "Jugendliche"], [21, 94, "Erwachsene"]], "fix", "https://mycma.ch/en-US/winter-prices/", "Preis an der Kasse. Online ist es oft günstiger."),
("davos", "Davos Klosters", "GR", 46.82, 9.81, 2300, "www.davosklostersmountains.ch", [[0, 0, "gratis"], [6, 35, "Kinder"], [13, 61, "Jugendliche"], [18, 87, "Erwachsene"]], "fix", "https://www.davosklostersmountains.ch/de/mountains/winter/tarife-tickets/ski-regionalpass", "Tageskarte für Parsenn (102 km Pisten) oder Jakobshorn (49 km). Die App rechnet mit dem Berg, auf dem mehr Pisten offen sind. Der Regionalpass für alle Berge kostet für Erwachsene 94 Franken. Frauen erhalten den Seniorenrabatt von Montag bis Freitag schon ab 64."),
("elm", "Elm", "GL", 46.92, 9.13, 1800, "www.elm.ch", [[0, 0, "gratis"], [6, 30, "Kinder"], [16, 44, "Jugendliche"], [20, 59, "Erwachsene"], [64, 53, "Senioren"]], "fix", "https://sportbahnenelm.ch/de/winter/tarife-2/tarife-allgemein.html", ""),
("engadin", "Engadin St. Moritz", "GR", 46.5, 9.8, 2400, "www.engadin.ch", [[0, 0, "gratis"], [6, 27.5, "Kinder"], [13, 55, "Jugendliche"], [18, 83, "Erwachsene"]], "tag", "https://booking.engadin.ch/de/skitickets/tages--und-mehrtageskarten", "Gilt für das gesamte Oberengadin."),
("titlis", "Engelberg-Titlis", "OW", 46.79, 8.42, 2000, "www.titlis.ch", [[0, 0, "gratis"], [6, 27, "Kinder"], [16, 50.5, "Jugendliche"], [20, 67, "Erwachsene"]], "tag", "https://shop.titlis.ch/", ""),
("flums", "Flumserberg", "SG", 47.08, 9.27, 1800, "www.flumserberg.ch", [[0, 0, "gratis"], [6, 38, "Kinder"], [16, 61, "Jugendliche"], [20, 76, "Erwachsene"]], "fix", "https://www.flumserberg.ch/de/informationen/Tarife-Tickets/Ein-Mehrtages-Skitickets", "Von Montag bis Freitag günstiger als am Wochenende und an Feiertagen."),
("glacier", "Glacier 3000", "VD", 46.33, 7.21, 2600, "www.glacier3000.ch", [[0, 0, "gratis"], [6, 54, "Kinder"], [16, 78, "Jugendliche"], [24, 84, "Erwachsene"], [65, 78, "Senioren"]], "fix", "https://www.glacier3000.ch/en/ticketing", ""),
("gstaad", "Gstaad", "BE", 46.47, 7.32, 1700, "www.gstaad.ch", [[0, 0, "gratis"], [6, 45, "Kinder"], [16, 68, "Jugendliche"], [20, 89, "Erwachsene"]], "offen", "https://bergbahnen-gstaad.ch/en/winter/tariffs-shop/winter-tariff-overview", ""),
("ybrig", "Hoch-Ybrig", "SZ", 47.01, 8.8, 1700, "www.hoch-ybrig.ch", [[0, 0, "gratis"], [6, 35, "Kinder"], [16, 62, "Jugendliche"], [20, 62, "Erwachsene"], [60, 56, "Senioren"]], "fix", "https://www.hoch-ybrig.ch/winter/tarife/tages-nachmittagskarten/", "In Ausbildung von 16 bis 25 kostet die Karte mit Ausweis 56 Franken."),
("jungfrau", "Jungfrau Ski Region", "BE", 46.6, 7.96, 2000, "www.jungfrau.ch", [[0, 0, "gratis"], [6, 38, "Kinder"], [16, 45, "Jugendliche"], [20, 83, "Erwachsene"]], "tag", "https://www.jungfrau.ch/de-ch/jungfrau-ski-region/skipass-kaufen/", "Bis zu drei Kinder fahren samstags gratis mit einem Erwachsenen."),
("klewenalp", "Klewenalp-Stockhütte", "NW", 46.94, 8.48, 1700, "www.klewenalp.ch", [[0, 0, "gratis"], [10, 37, "Kinder und Jugendliche"], [20, 61, "Erwachsene"]], "fix", "https://www.klewenalp.ch/informationen/preise", "Preis im Normaltarif. In der Nebensaison ist es unter der Woche günstiger."),
("laax", "Flims Laax Falera", "GR", 46.86, 9.21, 2200, "www.flimslaax.com", [[0, 0, "gratis"], [6, 29, "Kinder"], [13, 56, "Jugendliche"], [18, 83.5, "Erwachsene"], [64, 75, "Senioren"]], "tag", "https://shop.laax.com/products/ski-daytickets", ""),
("paccots", "Les Paccots", "FR", 46.51, 6.97, 1400, "www.les-paccots.ch", [[0, 0, "gratis"], [6, 30, "Kinder"], [17, 45, "Erwachsene"], [65, 35, "Senioren"]], "fix", "https://station-les-paccots.ch/tarifs/", "In Ausbildung kostet die Karte 35 Franken."),
("leukerbad", "Leukerbad", "VS", 46.39, 7.66, 2200, "www.leukerbad.ch", [[0, 0, "gratis"], [6, 41, "Kinder"], [16, 68, "Erwachsene"]], "fix", "https://leukerbad.ch/en/shop#/cablecars", "Je früher gebucht, desto günstiger."),
("leysin", "Leysin – Les Mosses", "VD", 46.36, 7.03, 1900, "www.aigle-leysin-lesmosses.ch", [[0, 0, "gratis"], [6, 47, "Kinder"], [16, 66, "Jugendliche"], [24, 73, "Erwachsene"], [65, 66, "Senioren"], [78, 0, "gratis"]], "fix", "https://www.tlml.ch/forfait-tarif-hiver/", ""),
("hasliberg", "Meiringen-Hasliberg", "BE", 46.74, 8.23, 2000, "www.meiringen-hasliberg.ch", [[0, 0, "gratis"], [6, 33, "Kinder"], [16, 49, "Jugendliche"], [20, 65, "Erwachsene"]], "fix", "https://shop.e-guma.ch/bergbahnen-meiringen-hasliberg/de/tickets/1-tagespass-ski-winter-2026-2027-2840279", ""),
("frutt", "Melchsee-Frutt", "OW", 46.77, 8.27, 2000, "www.melchsee-frutt.ch", [[0, 0, "gratis"], [6, 28, "Kinder"], [16, 49, "Jugendliche"], [20, 69, "Erwachsene"]], "fix", "https://www.frutt.ch/planen-buchen/wintersport-tarife", ""),
("moleson", "Moléson", "FR", 46.55, 7.02, 1800, "www.moleson.ch", [[0, 0, "gratis"], [6, 31, "Kinder"], [16, 39, "Jugendliche"], [25, 49, "Erwachsene"], [64, 47, "Senioren"]], "fix", "https://www.moleson.ch/tarifs/", ""),
("obersaxen", "Obersaxen Mundaun", "GR", 46.71, 9.1, 2000, "www.obersaxen.ch", [[0, 0, "gratis"], [6, 30, "Kinder"], [13, 50, "Jugendliche"], [18, 67, "Erwachsene"], [65, 60, "Senioren"]], "fix", "https://www.obersaxen-mundaun.ch/de/tickets-tarife/wintertarife", ""),
("pizol", "Pizol", "SG", 46.98, 9.42, 2000, "www.pizol.com", [[0, 0, "gratis"], [6, 37, "Kinder"], [16, 56, "Jugendliche"], [20, 74, "Erwachsene"], [65, 63, "Senioren"]], "tag", "https://tickets.pizol.com/de/Winter/store#/de/Winter/buy?skugroup_id=6801", ""),
("saasfee", "Saas-Fee", "VS", 46.09, 7.91, 2500, "www.saas-fee.ch", [[0, 0, "gratis"], [6, 44, "Kinder"], [16, 73, "Jugendliche"], [20, 86, "Erwachsene"]], "fix", "https://www.saas-fee.ch/de/winter-im-saastal/skipasspreise/saas-fee", ""),
("savognin", "Savognin", "GR", 46.59, 9.55, 2200, "www.savognin.ch", [[0, 0, "gratis"], [6, 31.5, "Kinder"], [16, 52, "Jugendliche"], [20, 57.5, "Erwachsene"]], "tag", "https://www.valsurses.ch/de/ferien-buchen/webshop-erlebnisse#/skipaesse", "Kinder von 6 bis 9 zahlen in Begleitung eines Eltern- oder Grosselternteils mit Ticket nur rund 9 Franken."),
("scuol", "Scuol Motta Naluns", "GR", 46.82, 10.26, 2200, "www.bergbahnen-scuol.ch", [[0, 0, "gratis"], [6, 30, "Kinder"], [16, 51, "Jugendliche"], [20, 60, "Erwachsene"], [64, 58, "Senioren"]], "tag", "https://shop.bergbahnen-scuol.ch/de/product/MOTTA-NALUNS", ""),
("soerenberg", "Sörenberg", "LU", 46.8, 8.0, 1500, "www.soerenberg.ch", [[0, 0, "gratis"], [8, 32, "Kinder und Jugendliche"], [20, 64, "Erwachsene"], [65, 51, "Senioren"]], "fix", "https://www.soerenberg.ch/de/infos-service/bergbahnen/preise-verguenstigungen", ""),
("stoos", "Stoos", "SZ", 46.97, 8.66, 1700, "www.stoos.ch", [[0, 0, "gratis"], [6, 28, "Kinder"], [16, 43, "Jugendliche"], [20, 58, "Erwachsene"], [64, 52, "Senioren"]], "fix", "https://www.stoos.ch/de/pages/wintersportticket-preise", "Preis im Onlineshop. An der Kasse kostet die Karte 2 Franken mehr."),
("toggenburg", "Toggenburg (Chäserrugg)", "SG", 47.17, 9.3, 2000, "www.chaeserrugg.ch", [[0, 0, "gratis"], [6, 27, "Kinder"], [16, 46, "Jugendliche"], [20, 54, "Erwachsene"]], "tag", "https://shop.chaeserrugg.ch/products/skitickets", "Gilt für das Gebiet Chäserrugg."),
("verbier", "Verbier 4 Vallées", "VS", 46.09, 7.26, 2300, "www.verbier4vallees.ch", [[0, 0, "gratis"], [7, 47, "Kinder"], [15, 80, "Jugendliche"], [25, 94, "Erwachsene"], [77, 0, "gratis"]], "fix", "https://verbier4vallees.ch/de/nuetzliche-informationen/preise-winter", "Gilt für die ganzen 4 Vallées. Nur Verbier und La Tzoumaz kosten für Erwachsene 86 Franken."),
("villars", "Villars-Gryon-Les Diablerets", "VD", 46.32, 7.09, 1800, "www.villars-diablerets.ch", [[0, 0, "gratis"], [6, 49, "Kinder"], [16, 68, "Jugendliche"], [24, 75, "Erwachsene"], [65, 68, "Senioren"], [78, 0, "gratis"]], "fix", "https://www.tvgd.ch/tarifs/", "Online im Voraus oft günstiger."),
("zermatt", "Zermatt", "VS", 46.0, 7.73, 2500, "www.zermatt.ch", [[0, 0, "gratis"], [9, 47, "Kinder"], [16, 80, "Jugendliche"], [20, 94, "Erwachsene"]], "tag", "https://www.matterhornparadise.ch/de/buchen/tickets/skipass-winter", "Unter 16 samstags gratis."),
]
# Erwachsenenpreise pro Tag aus den Ticketshops, ab dem genannten Datum fortlaufend. None = nicht abgefragt.
TAGE={
"adelboden":("2026-12-25",[78,82,78,81,79,78,78, 78,74,72,71,72,72,70,68,65,64,63,63,64,64,66,67,67,66,66,66,66,68,67,68,66,65,66,66,67,69,75]),
"aletsch":("2026-12-25",[77,79,79,80,80,78,77, 74,71,70,70,69,69,68,67,66,64,62,62,62,62,62,63,62,61,61,61,61,62,64,65,65,65,65,65,65,68,68]),
"arosa":("2026-12-25",[71,77,73,73,71,69,69, 71,71,69,71,67,67,57,69,71,60,60,56,55,63,70,69,66,62,56,58,61,67,69,65,60,56,58,56,64,67,67]),
"engadin":("2026-12-25",[106,111,114.5,119,121.5,121,119.5, 114,107.5,100.5,95.5,89.5,86,87,79.5,77,71.5,71.5,72,73,74,69.5,77,75.5,74.5,73.5,75,77.5,79,83,85,86.5,88,89.5,89,91.5,95,100.5, 102,102.5,103,109,101,95.5,104.5]),
"titlis":("2026-12-25",[75,81,76,80.5,79.5,77.5,76, 73.5,73,70.5,70.5,70.5,69,65,67,68,66.5,58,56.5,56.5,58,62.5,67.5,67.5,59,59,58.5,60,62.5,67,66.5,61,60,60,60.5,63.5,65,67]),
"laax":("2026-12-25",[92,109,102.5,108.5,108.5,108.5,108.5, 102.5,94,89,89.5,85.5,84.5,81,79,80.5,70,64.5,63.5,64.5,65,72.5,99.5,76.5,66,67,64.5,67,71.5,83.5,80.5,71,71,70,73,78.5,87,83]),
"pizol":("2026-12-25",[74]*7+[74,74,74,72,72,72,72,72,74,74]+[69,69,69,69,72,74,74]*3),
"jungfrau":("2026-12-25",[83]*7+[83,83,83]+[79,79,79,79,79,83,83]*4),
"savognin":("2026-12-25",[66.5,71,70.5,72,71,69,68.5, 68.5,65,63.5,62.5,61.5,59.5,59,58.5,58,56,54.5,54.5,54.5,54.5,55.5,58.5,56,54,54.5,54.5,54.5,54.5,57.5,59.5,59,58.5,59.5,59.5,59.5,63,69.5]),
"scuol":("2026-12-25",[68,68,68,67.5,67,67,67, 67,66,66,67,67,66.5,65.5,64.5,64.5,61,60,60,60,59.5,59.5,59.5,59.5,59.5,59,59,59.5,60,60,62,62,62,62,62,61.5,64,64]),
"toggenburg":("2026-12-25",[62.5,64,63.5,67,67,65,64.5, 62.5,63,62,54,55,55,50,49.5,55.5,56,46.5,46.5,46,47,48,54.5,55.5,45,45,45,45,45.5,54,54,46,46,46,47,46,54,56.5]),
"zermatt":("2026-12-25",[112,109,109,110,110,109,109, 107,104,None,None,None,None,None,None,94]),
}
# Unter 16 samstags ohne Bedingung gratis
SAMSTAG={"aletsch","zermatt"}
# Montag bis Freitag ausser an Feiertagen: andere Preise nach Gruppe, dazu Seniorenpreis (ab Alter, CHF)
FEIERTAGE={"2026-12-25","2026-12-26","2027-01-01"}
WOCHE={"flums":{"Kinder":36,"Jugendliche":57.5,"Erwachsene":72}}
WOCHE_SENIOR={"frutt":(64,52),"davos":(65,78.3),"flums":(65,57.6)}

from datetime import date,timedelta
def tagespreis(g,tag,neu=None):
    """Preise eines Gebiets für einen Tag und ob sie genau für diesen Tag gelten ("tag", "fix", "richt", "offen").
    neu: frisch abgerufene Preise nach Gruppe, haben Vorrang vor TAGE."""
    i,basis,art=g[0],g[7],g[8];p=[list(x) for x in basis];d=date.fromisoformat(tag);stand=art
    if art=="tag":
        start,werte=TAGE[i];n=(d-date.fromisoformat(start)).days
        e=(neu or {}).get("Erwachsene") or (werte[n] if 0<=n<len(werte) else None)
        if e is None:stand="richt"
        else:
            f=e/next(x[1] for x in basis if x[2]=="Erwachsene")
            for x in p:x[1]=e if x[2]=="Erwachsene" else (neu or {}).get(x[2]) or round(x[1]*f*2)/2
    if d.weekday()<5 and tag not in FEIERTAGE:
        for x in p:x[1]=WOCHE.get(i,{}).get(x[2],x[1])
        if i in WOCHE_SENIOR:p.append([*WOCHE_SENIOR[i],"Senioren"])
    if d.weekday()==5 and i in SAMSTAG:
        for x in p:
            if x[2]=="Kinder":x[1]=0
    return p,stand
