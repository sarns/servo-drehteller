#!/usr/bin/env python3
"""Erzeugt aus cad/drehteller.step die SolidCraft-Datei mit Zeichnung und die PDF.

Aufruf:  python3 zeichnung/zeichnung.py [Pfad zu solidcraft-cli]
Braucht SolidCraft ab 0.73 (https://github.com/tangency-labs/solidcraft).

Jedes Maß misst SolidCraft am Modell. Weicht ein Wert vom hier eingetragenen
Sollwert ab oder fehlt eine Kante, bricht das Skript ab. Ändert sich das Modell,
müssen also die betroffenen Zeilen unten angepasst werden.
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
STEP = HIER.parent / "cad" / "drehteller.step"
CLI = sys.argv[1] if len(sys.argv) > 1 else "solidcraft-cli"
TMP = Path(tempfile.mkdtemp())
PROFIL = {"angle_decimals": 2, "edition": "ISO 129-1:2018", "id": "iso_decimal_comma", "length_decimals": 2, "name": "ISO, Dezimalkomma", "number": {"groups": False, "leading_zero": True, "marker": "comma", "ties": "half_even", "trailing_zeros": False}, "repeat": "times", "tolerance_decimals": 2, "version": 1}
S1, S2, S3, S4, S5, S6, S7 = BLAETTER = ["1 Zusammenbau", "2 Gehäuse", "3 Boden", "4 Motorhalter", "5 Drehteller", "6 Kugelkäfig", "7 Drehknopf"]
V = {}      # Kurzname der Ansicht -> id
C = []      # gesammelte Befehle
NAMES = []  # (Befehl, Kurzname) neuer Ansichten
EXP = []    # (Befehl, Ansicht, Sollwert)


def run(cmds, inp, save=None):
    (TMP / "c.json").write_text(json.dumps({"commands": cmds}))
    a = [CLI, "run", str(TMP / "c.json"), "--in", str(inp), "--results", "--quiet", "--json-out", str(TMP / "r.json")]
    p = subprocess.run(a + (["--save", str(save)] if save else []), capture_output=True, text=True)
    r = json.loads((TMP / "r.json").read_text())
    if p.returncode or isinstance(r, dict):
        e = r["error"] if isinstance(r, dict) else {}
        sys.exit(f"Fehler: {e.get('error', p.stderr)}\n{json.dumps(cmds[e['step'] - 1], ensure_ascii=False) if 'step' in e else ''}")
    return r


def flush(inp, save):
    """Führt die gesammelten Befehle aus und merkt sich die ids neuer Ansichten."""
    r = run(C, inp, save)
    for i, n in NAMES:
        V[n] = r[i]["view"]
    C.clear(); NAMES.clear()
    return r


def oeffnen(): c("drawing.open", drawing="Foto-Drehteller", reply="short")
def c(cmd, **p): C.append({"command": cmd, "params": p})
def P(x, y, r, z, a=50): return [x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z]
def Py(x, z, r, y, a=50): return [x + r * math.cos(math.radians(a)), y, z + r * math.sin(math.radians(a))]


def sect(parent, pts, arrows, at, name):
    c("drawing.view.section", parent=V[parent], line={"kind": "full", "points": pts, "arrows": arrows}, place={"at": at}); NAMES.append((len(C) - 1, name))


def det(parent, centre, r, scale, at, name):
    c("drawing.view.detail", parent=V[parent], boundary={"circle": {"centre": centre, "radius": r}}, scale=scale, place={"at": at}); NAMES.append((len(C) - 1, name))


# ===== Teilenummern =====
# part numbers, descriptions
GEDRUCKT={3:("DT-01","Gehäuse, gedruckt"),5:("DT-02","Boden, gedruckt"),7:("DT-03","Motorhalter, gedruckt"),13:("DT-04","Drehteller, gedruckt"),15:("DT-05","Kugelkäfig, gedruckt"),48:("DT-06","Drehknopf, gedruckt")}
GEKAUFT={9:("K-01","Schrittmotor NEMA 17, 42 × 42 × 40 mm"),11:("K-01.1","Motorwelle (Teil von K-01)"),17:("K-02","Stahlkugel 6 mm"),
50:("K-03","Drehgeber KY-040 mit Taster"),52:("K-03.1","Achse des Drehgebers (Teil von K-03)"),54:("K-03.2","Mutter des Drehgebers (Teil von K-03)"),
56:("K-04","DC-Einbaubuchse 5,5 × 2,1 mm, M11"),60:("K-04.1","Mutter der Strombuchse (Teil von K-04)"),58:("K-05","Klinkenbuchse 3,5 mm stereo, M8"),62:("K-05.1","Mutter der Klinkenbuchse (Teil von K-05)"),
64:("K-06","Lochrasterplatine 50 × 70 mm, bestückt"),66:("K-07","ESP32 DevKit (WROOM-32), 30 Pins"),68:("K-08","Motortreiber TMC2209"),70:("K-09","Spannungswandler MP1584, 12 V auf 5 V"),
72:("K-10","Klebefuß Gummi, Ø 12 × 3 mm"),85:("K-11","Sicherungshalter Schurter 8601.2001.08, 2 A flink"),87:("K-12","Schottky-Diode SB540 oder 1N5822"),
89:("N-01","Zylinderschraube ISO 4762 M3 × 8"),94:("N-02","Zylinderschraube ISO 4762 M3 × 10"),99:("N-03","Senkschraube ISO 10642 M3 × 10")}
for k,(n,d) in GEDRUCKT.items(): c("component.metadata.set",component=k,part_number=n,description=d)
for k,(n,d) in GEKAUFT.items(): c("component.metadata.set",component=k,part_number=n,description=d,bom_type="purchased")
c("document.metadata.set",values={"project":"Foto-Drehteller","part_number":"DT-00","description":"Foto-Drehteller mit Schrittmotor","material":"siehe Stückliste"})

# ===== Blätter und Ansichten =====
c("explode.create",name="Explosion",moves=
 [{"occurrence":14,"translate":[0,0,130]},{"occurrence":16,"translate":[0,0,65]}]+[{"occurrence":i,"translate":[0,0,95]} for i in range(18,48)]
 +[{"occurrence":i,"translate":[0,0,-75]} for i in (8,)]+[{"occurrence":i,"translate":[0,0,-110]} for i in (10,12)]
 +[{"occurrence":6,"translate":[0,0,-190]}])
c("drawing.create",name="Foto-Drehteller",language="de",projection="first",units="mm",template="iso-a1-assembly",first_sheet_name=S1,reply="short")
def sheet(n,size,scale):
    c("drawing.sheet.add",name=n,size={"standard":size},orientation="landscape",scale=scale,title_block="built-in")
def base(n,occ,view,pos,name,**k):
    p=dict(sheet=n,view=view,position_mm=pos,**k)
    if occ: p["source"]={"occurrences":[[2,occ]]}
    c("drawing.view.base",**p); NAMES.append((len(C)-1,name))
base(S1,None,"top",[135,300],"V1T",scale="1:1")
base(S1,None,"iso",[655,320],"V1E",scale="1:2",exploded="Explosion")
base(S1,None,"back",[410,480],"V1K",scale="1:1")
base(S1,None,"bottom",[410,115],"V1U",scale="1:2")
base(S1,None,"top",[450,300],"V1I",scale="1:1",hide=[[2,i] for i in [4,14,16]+list(range(18,48))])
sheet(S2,"a2","1:1")
base(S2,4,"front",[125,135],"V2F")
base(S2,4,"back",[345,300],"V2K")
base(S2,4,"bottom",[125,285],"V2U")
base(S2,4,{"direction":[-1,1,1],"up":[0,0,-1]},[515,330],"V2I",scale="1:2",visual_style="shaded_visible")
sheet(S3,"a2","1:1")
base(S3,6,"top",[140,210],"V3T")
base(S3,6,"iso",[480,340],"V3I",scale="1:2",visual_style="shaded_visible")
sheet(S4,"a3","1:1")
base(S4,8,"top",[110,170],"V4T")
base(S4,8,"iso",[310,220],"V4I",visual_style="shaded_visible")
sheet(S5,"a2","1:1")
base(S5,14,"top",[140,170],"V5T")
base(S5,14,{"direction":[-1,1,1],"up":[0,0,1]},[480,340],"V5I",scale="1:2",visual_style="shaded_visible")
base(S5,14,"bottom",[370,185],"V5U")
sheet(S6,"a3","1:1")
base(S6,16,"top",[115,130],"V6T")
base(S6,16,"iso",[330,230],"V6I",scale="1:2",visual_style="shaded_visible")
sheet(S7,"a3","2:1")
base(S7,49,{"direction":[0,1,0],"up":[0,0,1]},[80,200],"V7F")
base(S7,49,{"direction":[0,-1,0],"up":[0,0,1]},[230,200],"V7B")
base(S7,49,"iso",[340,230],"V7I",visual_style="shaded_visible")

c("drawing.set", profile=PROFIL)
flush(STEP, TMP / "1.sc")

oeffnen()
sect("V1T",[[-108,0],[108,0]],"left",[135,480],"V1A")
sect("V2F",[[0,-3],[0,70]],"right",[345,135],"V2A")
sect("V3T",[[-95,0],[95,0]],"left",[140,340],"V3A")
sect("V4T",[[-43,0],[43,0]],"left",[110,250],"V4A")
sect("V5T",[[-106,0],[106,0]],"left",[140,340],"V5A")
sect("V6T",[[-97,0],[97,0]],"left",[115,245],"V6A")
sect("V7F",[[0,18],[0,50]],"right",[165,200],"V7A")
sect("V1T",[[0,-112],[0,108]],"right",[290,300],"V1B")
c("drawing.table.add", sheet=S1, kind="parts_list")
V["table"] = flush(TMP / "1.sc", TMP / "2.sc")[-1]["table"]

oeffnen()
det("V2A",[-75,60],9,"5:1",[515,200],"V2D")
det("V5A",[0,64],20,"2:1",[325,336],"V5D")
det("V5U",[0,0],12,"4:1",[530,185],"V5E")
det("V6T",[75,0],7,"5:1",[270,125],"V6D")
det("V6A",[77.5,65.757],4.6,"8:1",[365,130],"V6E")
flush(TMP / "2.sc", TMP / "3.sc")

# Kantenmitten für die Positionsnummern im Zusammenbau
KANTEN = {18: "Stahlkugel 6 mm", 86: "Sicherungshalter mit Sicherung 2 A", 88: "Schottky-Diode", 61: "Mutter der Strombuchse", 59: "Kamerabuchse 3,5 mm",
          51: "Drehgeber mit Taster", 49: "Drehknopf", 55: "Mutter des Drehgebers", 100: "Senkschraube M3", 53: "Achse des Drehgebers"}
ED = {str(o): [e["mid"] for e in x["edges"]] for o, x in zip(KANTEN, run([{"command": "model.edges", "params": {"body": b}} for b in KANTEN.values()], TMP / "3.sc"))}

oeffnen()
# ===== Schriftfelder und Maße =====
# ---------- title blocks
SHEETS=[(S1,"Foto-Drehteller, Zusammenbau","DT-00","Zusammenbau","siehe Stückliste"),(S2,"Gehäuse","DT-01","Teilezeichnung","PETG, 3D-Druck"),(S3,"Boden","DT-02","Teilezeichnung","PETG, 3D-Druck"),
(S4,"Motorhalter","DT-03","Teilezeichnung","PETG, 3D-Druck"),(S5,"Drehteller","DT-04","Teilezeichnung","PETG, 3D-Druck"),(S6,"Kugelkäfig","DT-05","Teilezeichnung","PETG, 3D-Druck"),(S7,"Drehknopf","DT-06","Teilezeichnung","PETG, 3D-Druck")]
for s,t,n,ty,m in SHEETS:
    c("drawing.sheet.set",sheet=s,title_block_overrides={"title":t,"identification_number":n,"document_type":ty,"document_status":"Entwurf","material":m,"mass":"–","created_by":"Claude (SolidCraft)","date_of_issue":"2026-12-26","general_tolerances":"Nennmaße aus dem 3D-Modell, Toleranzen nicht festgelegt","finish":"–"})
def dim(view,kind,exp,off=None,text=None,**k):
    p=dict(view=V[view],kind=kind,**k)
    if off is not None: p["offset_mm"]=off
    if text: p["override_text"]=text
    c("drawing.dimension.add",**p); EXP.append((len(C)-1,view,exp,text))
Occ={"V2":4,"V3":6,"V4":8,"V5":14,"V6":16,"V7":49}
def pt(view,p):
    return {"point":p,"path":[2,Occ[view[:2]]]}
def ce(view,p): return {"centre":p,"path":[2,Occ[view[:2]]]}
def h(view,a,b,exp,off,text=None,d="horizontal",**k): dim(view,{"linear":{"a":pt(view,a),"b":pt(view,b),"direction":d}},exp,off,text,**k)
def v(view,a,b,exp,off,text=None,**k): h(view,a,b,exp,off,text,"vertical",**k)
def cc(view,a,b,exp,off,text=None,d="horizontal",**k): dim(view,{"linear":{"a":ce(view,a),"b":ce(view,b),"direction":d}},exp,off,text,**k)
def dia(view,p,exp,text=None,to=None,diameter=True,**k):
    if to: k["text_to_mm"]=to
    dim(view,{"radial":{"edge":pt(view,p),"diameter":diameter}},exp,None,text,**k)
def snote(s,at,text,cap=3.5,**k): c("drawing.note.add",anchor={"sheet":s},at=at,content=text,cap_mm=cap,**k)
K=64.057*.53; z0=64.057; zb=61.857
K=64.057*.53; z0=64.057; zb=61.857
q=55.154
# --- Gehäuse
dia("V2F",Py(0,K,15,-85),30,to=[195,92]); dia("V2F",Py(0,K,3.65,-85),7.3,to=[58,92])
h("V2A",[0,-91,3],[0,91,3],182,-14,"⌀{value}")
h("V2A",[0,-82.8,64.057],[0,82.8,64.057],165.6,28,"⌀{value}")
h("V2A",[0,-14,64.057],[0,14,64.057],28,10,"⌀{value}")
v("V2A",[0,91,3],[0,82.8,64.057],61.057,14)
cc("V2K",Py(-16,22.123,5.65,85),Py(16,22.123,4.15,85),32,-28)
dia("V2K",Py(-16,22.123,5.65,85),11.3,to=[410,262]); dia("V2K",Py(16,22.123,4.15,85),8.3,to=[280,262])
dia("V2U",P(31,0,4.5,51),9,"4× {value}",to=[225,366])
dia("V2U",P(-31,0,1.3,51),2.6,"4× {value}, 10 tief",to=[35,372])
dia("V2U",P(-q,q,1.3,6),2.6,"4× {value}, 12 tief",to=[36,194])
cc("V2U",P(-31,0,1.3,51),P(31,0,1.3,51),62,60)
cc("V2U",P(-q,q,1.3,6),P(q,q,1.3,6),110.309,-45)
cc("V2U",P(q,q,1.3,6),P(q,-q,1.3,6),110.309,-50,d="vertical")
v("V2A",[0,-91,3],[0,-85,K-3.65],K-6.65,-14)
# --- Boden
dim("V3T",{"linear":{"a":pt("V3T",[13,51.2,11]),"b":ce("V3T",P(0,0,88.5,6,30)),"direction":"vertical"}},51.2,-68)
dia("V3T",[88.5*.866,-44.25,6],177,to=[245,120])
dia("V3T",P(q,q,1.7,6),3.4,"4× {value} durch, Senkung ⌀6,4 × 90° von unten",to=[255,290])
cc("V3T",P(-q,-q,1.7,6),P(q,-q,1.7,6),110.309,-45)
cc("V3T",P(q,-q,1.7,6),P(q,q,1.7,6),110.309,-58,d="vertical")
h("V3T",[-75.8,35.3,12],[-25.2,35.3,12],50.6,65)
v("V3T",[-75.8,-35.3,12],[-75.8,35.3,12],70.6,30)
dim("V3T",{"linear":{"a":pt("V3T",[-25.2,-35.3,12]),"b":ce("V3T",P(0,-32,1.5,6,-50)),"direction":"horizontal"}},25.2,-20)
h("V3T",[-13,51.2,11],[13,51.2,11],26,45)
v("V3T",[13,51.2,11],[13,64.8,11],13.6,-15)
v("V3T",[0,33.5,6],[0,-33.5,6],67,-30)
cc("V3T",P(7,-32,1.5,6,-50),P(14,-32,1.5,6,-50),7,-12,"4× {value}")
v("V3A",[88.5,0,3],[88.5,0,6],3,-12)
# --- Motorhalter
dia("V4T",[37*.707,-37*.707,51],74,to=[160,125]); dia("V4T",[11.3*.707,11.3*.707,51],22.6,to=[165,190])
dia("V4T",P(-15.5,15.5,1.7,51),3.4,"4× {value}",to=[45,205]); dia("V4T",P(0,-31,1.9,51),3.8,"4× {value}",to=[140,115])
cc("V4T",P(-15.5,-15.5,1.7,51),P(15.5,-15.5,1.7,51),31,-35)
cc("V4T",P(15.5,-15.5,1.7,51),P(15.5,15.5,1.7,51),31,-45,d="vertical")
cc("V4T",P(-31,0,1.9,51),P(31,0,1.9,51),62,50)
v("V4A",[37,0,47.6],[37,0,51],3.4,-10); v("V4A",[-36.4,0,47],[-37,0,51],4,10)
# --- Drehteller
dia("V5T",[70.71,-70.71,75],200,to=[245,95])
h("V5A",[-82,0,68.5],[82,0,68.5],164,-38,"⌀{value}")
h("V5A",[-11,0,55],[11,0,55],22,-12,"⌀{value}")
v("V5A",[100,0,75],[11,0,55],20,-26)
v("V5A",[100,0,73],[100,0,75],2,-12)
v("V5A",[-100,0,75],[-82,0,68.5],6.5,12)
# --- Käfig
dia("V6T",[81.5*.707,-81.5*.707,67.457],163,to=[195,60])
v("V6A",[81.5,0,64.057],[81.5,0,67.457],3.4,-10)
# --- Drehknopf
K=64.057*.53; z0=64.057; zb=61.857
a=math.radians(7.5)
dia("V7F",[12*math.cos(a),-103.7,K+12*math.sin(a)],24,to=[112,245])

h("V2A",[0,-77.8,z0],[0,77.8,z0],155.6,19,"⌀{value}")
h("V2D",[0,77.8,z0],[0,72.2,z0],5.6,10); h("V2D",[0,75.6,zb],[0,74.4,zb],1.2,-30); v("V2D",[0,72.2,z0],[0,74.4,zb],2.2,-22); v("V2D",[0,72,59.057],[0,72.2,z0],5,-36)
h("V5D",[-2.6,0,57],[2.1,0,57],4.7,-20); h("V5D",[-3.1,0,55],[3.1,0,55],6.2,-10,"⌀{value}")
v("V5D",[3.1,0,55],[3.1,0,57],2,-30); v("V5D",[-3.1,0,55],[-2.6,0,72],17,32); h("V5D",[-15,0,68.5],[15,0,68.5],30,22,"⌀{value}")
v("V5D",[11,0,64.5],[15,0,68.5],4,-20)
dia("V5E",P(0,0,2.6,57,200),5.2,to=[500,215]); dia("V5E",P(0,0,3.1,55,-50),6.2,to=[590-22,146]); 
h("V5T",[92,.35,75],[98,.35,75],6,14)
zt=67.457
dia("V6D",P(75,0,3.2,zt,50),6.4,to=[305,150]); dia("V6D",P(75,0,4.45,zt,120),8.9,to=[235,165]); v("V6D",[70.7441,-1.3,zt],[70.7441,1.3,zt],2.6,18)
dia("V6T",P(0,0,78.4,zt,6),156.8,to=[60,45])
v("V6E",[81.5,0,z0],[81.5,0,zt],3.4,-10); v("V6E",[78.25,0,z0+1],[78.25,0,z0+2.4],1.4,20); h("V6E",[78.25,0,z0+2.4],[81.5,0,zt],3.25,10)
h("V7A",[0,-86.2,K+11.5],[0,-104.7,K+10.5],18.5,12); v("V7A",[0,-86.2,K-7],[0,-86.2,K+7],14,12,"⌀{value}")
h("V7A",[0,-86.2,K-7],[0,-90.2,K-7],4,-18); h("V7A",[0,-86.2,K-7],[0,-102.5,K-3.1],16.3,-30)
h("V7B",[-3.1,-90.2,K],[1.6,-90.2,K-2.6552],4.7,-32); dia("V7B",Py(0,K,3.1,-90.2,160),6.2,to=[270,235]); dia("V7B",Py(0,K,7,-86.2,40),14,to=[270,165])
snote(S2,[20,392],"Ansicht von unten",3.5); snote(S2,[300,350],"Rückansicht",3.5)
snote(S2,[300,243],"Beschriftung „12 V“ und „KAMERA“: 0,5 mm tief\nKugellaufbahn: V-Rille 45°, Mitte auf ⌀150, umlaufend\nWandstärke 3 mm, Deckplatte 5 mm",3.5)
snote(S3,[300,250],"Auflage für Lochrasterplatine 50 × 70 mm:\n4 Ecken, 6 mm hoch, davon 2 mm Tasche\nLüftung: 5 Schlitze, 3 mm breit\nWiege für Sicherungshalter: 2 Wangen, 2 mm dick, 5 mm hoch\nDer Sicherungshalter (⌀16) liegt auf den Kanten der Wangen",3.5)
snote(S4,[215,130],"Fase unten außen: 0,6 × 45°\nBefestigung an den Pfosten: 4 Löcher auf ⌀62\nMotor: 4 Löcher im Quadrat 31 × 31",3.5)
snote(S5,[30,52],"Winkelmarken: 0,4 mm tief, 0,7 mm breit, alle 10°\n3 mm lang, alle 30° 6 mm lang",3.5); snote(S5,[300,80],"Ansicht von unten",3.5)
snote(S6,[215,275],"30 Kugeltaschen für 6-mm-Kugeln, alle 12° auf ⌀150",3.5)
snote(S7,[40,120],"24 Griffrillen R1, alle 15°\nFase vorn: 1 × 45°\nZeigerstrich: 1,4 mm breit, 0,5 mm tief",3.5)

# ===== Zusammenbau =====
col=lambda k,h,w,al="left":{"name":k,"heading":h,"align":al,"width_mm":w,"content":[{"field":{"source":"row","key":k}}]}
c("drawing.table.edit",table=V["table"],set={"cap_mm":2.5,"row_height_mm":5.5,"columns":[col("item","POS",10,"centre"),col("quantity","MENGE",14,"centre"),col("part_number","TEIL-NR.",18),col("description","BENENNUNG",88)]})
for n in V:
    if n[:1]=="V" and n in("V2U","V3T","V4T","V5U","V6T","V7F","V7B","V2A","V5A","V7A"): c("drawing.auto_center_mark.set",view=V[n],enabled=True)
def bal(view,occ,p,at):
    if str(occ) in ED: p=min((e for e in ED[str(occ)]),key=lambda e:sum((e[k]-p[k])**2 for k in range(3)))[:3]
    c("drawing.balloon.add",view=V[view],edge={"point":p,"path":[2,occ]},at=at,at_edge="picked")
bal("V1A",14,[-100,0,75],[-85,52]); bal("V1A",16,[-81.5,0,67.457],[-64,52]); bal("V1A",4,P(0,0,82.8,64.057,3),[116,20])
bal("V1A",8,[-37,0,51],[-26,52]); bal("V1A",10,[-21.15,0,47],[-10,52]); bal("V1A",12,P(0,0,2.5,71),[12,52])
bal("V1A",6,P(0,0,88.5,3,-3),[112,-25])
dim("V1A",{"linear":{"a":{"point":[-100,0,75],"path":[2,14]},"b":{"point":[100,0,75],"path":[2,14]},"direction":"horizontal"}},200,30,"⌀{value}")

bal("V1A",18,[75,0,65.5],[64,52]); bal("V1A",95,P(31,0,2.75,44,40),[45,-52]); bal("V1A",81,P(82,0,6,3,-40),[95,-52])
# Rückansicht: x nach links
bal("V1K",57,Py(-16,22.123,7,87,60),[60,-52]); bal("V1K",63,Py(16,22.123,5.5,87,120),[-60,-52])
# Draufsicht Elektronik, Mitte = 0,0
bal("V1I",65,[-60,35,11.6],[-95,62]); bal("V1I",67,[-74,10,21.7],[-108,30]); bal("V1I",69,[-43.15,5,21.7],[-108,-45]); bal("V1I",71,[62.5,15,8.6],[108,30])
bal("V1I",86,[10,66,15.3],[35,98]); bal("V1I",88,[-38,-30.65,14.35],[-70,-80]); bal("V1I",90,P(-15.5,-15.5,2.75,54,240),[-40,-95]); bal("V1I",61,P(-16,79.5,8,22,90),[-60,98]); bal("V1I",59,[20,68,22.1],[70,90])
bal("V1I",51,[8,-73.9,33],[60,-90]); bal("V1I",49,[11.9,-95,K],[60,-110]); bal("V1I",55,[4,-86,K+5],[85,-70])
bal("V1U",100,P(q,q,2.9,3,30),[62,-45])
bal("V1B",53,[3,-95,K],[60,-110])
for y,t in((418+110-3,"Rückansicht"),(180,"Ansicht von unten, M 1:2"),(415,"Draufsicht ohne Drehteller, Käfig und Gehäuse")): snote(S1,[365,y],t)
snote(S1,[615,430],"Explosionsansicht, M 1:2")
dim("V1A",{"linear":{"a":{"point":[-100,0,75],"path":[2,14]},"b":{"centre":P(-82,0,5.4,0,-40),"path":[2,83]},"direction":"vertical"}},75,14)

c("drawing.check")
ZIEL = HIER / "drehteller.sc"
soll = list(EXP)
r = flush(TMP / "3.sc", ZIEL)
falsch = [(v_, e, r[i].get("value")) for i, v_, e, _ in soll if r[i].get("value") is None or abs(r[i]["value"] - e) > 0.006]
probleme = [f for f in r[-1]["findings"] if f["kind"] not in ("overridden", "empty_field")]
if falsch or probleme:
    ZIEL.unlink(); sys.exit(f"Maße passen nicht: {falsch}\nPrüfung: {probleme}")
run([{"command": "drawing.open", "params": {"drawing": "Foto-Drehteller", "reply": "short"}},
     {"command": "drawing.export", "params": {"sheets": BLAETTER, "format": "pdf", "stamp": False, "path": str(HIER / "drehteller-zeichnung.pdf")}}], ZIEL)
print(len(soll), "Maße stimmen mit dem Modell überein")
