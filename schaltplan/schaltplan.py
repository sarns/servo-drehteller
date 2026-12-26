import sys, html
out=[]; pins={}; wires=[]; ends=[]   # ends: (x,y,net) von Tags und GND-Symbolen
COL={'12V_EIN':'--v12','12V_F':'--v12','+12V':'--v12','+5V':'--v5','3V3':'--v3','GND':'--gnd'}
def c(n): return f'var({COL.get(n,"--sig")})'
def T(x,y,s,sz=15,a='start',w=400,col='currentColor'):
    out.append(f'<text x="{x}" y="{y}" font-size="{sz}" text-anchor="{a}" font-weight="{w}" style="fill:{col}">{html.escape(s)}</text>')
def raw(s): out.append(s)
def box(x0,y0,x1,y1,ref,name,sub=None):
    raw(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="3" style="fill:var(--part);stroke:currentColor" stroke-width="2"/>')
    T(x0,y0-(26 if sub else 9),f'{ref}  {name}',16,w=700)
    if sub: T(x0,y0-8,sub,13.5)
def pin(ref,p,x,y,net,side,label=None):
    pins[f'{ref}.{p}']=(x,y,net)
    T(x+(9 if side=='L' else -9),y+5,label or p,14,'start' if side=='L' else 'end')
def w(net,*pts):
    wires.append((net,pts))
    raw(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" style="stroke:{c(net)}" stroke-width="{3 if net in COL and net not in("GND","3V3") else 2}"/>')
def dot(x,y,net): raw(f'<circle cx="{x}" cy="{y}" r="5" style="fill:{c(net)}"/>')
def gnd(x,y):
    ends.append((x,y,'GND'))
    for i,h in enumerate((13,8,3)): raw(f'<line x1="{x-h}" y1="{y+i*5}" x2="{x+h}" y2="{y+i*5}" style="stroke:var(--gnd)" stroke-width="2.5"/>')
def tag(x,y,net,d,label):
    ends.append((x,y,net)); W=62
    p=[(x,y),(x+d*10,y-13),(x+d*W,y-13),(x+d*W,y+13),(x+d*10,y+13)]
    raw(f'<polygon points="{" ".join(f"{a},{b}" for a,b in p)}" style="fill:{c(net)}"/>'); T(x+d*(W+10)/2,y+5,label,14,'middle',700,'var(--bg)')

# ---- Stromversorgung ----
T(60,38,'Stromversorgung',20,w=700)
box(60,105,170,200,'J1','Strombuchse','5,5 × 2,1 mm, Plus innen')
pin('J1','Mitte',170,130,'12V_EIN','R','Mitte +'); pin('J1','Hülse',170,170,'GND','R','Hülse −')
w('12V_EIN',(170,130),(250,130)); w('GND',(170,170),(210,170),(210,190)); gnd(210,190)
raw('<rect x="250" y="120" width="70" height="20" style="fill:var(--part);stroke:currentColor" stroke-width="2"/><line x1="250" y1="130" x2="320" y2="130" stroke="currentColor" stroke-width="1.5"/>')
pins['F1.1']=(250,130,'12V_EIN'); pins['F1.2']=(320,130,'12V_F')
T(285,82,'F1  Sicherung',16,'middle',700); T(285,102,'2 A flink, 5 × 20 mm',13.5,'middle')
w('12V_F',(320,130),(420,130))
raw('<polygon points="420,116 420,144 446,130" style="fill:var(--part);stroke:currentColor" stroke-width="2"/><path d="M440 121v-5h6v28h6v-5" fill="none" stroke="currentColor" stroke-width="2.5"/>')
pins['D1.A']=(420,130,'12V_F'); pins['D1.K']=(446,130,'+12V')
T(436,82,'D1  Schottky-Diode',16,'middle',700); T(436,102,'SB540, Ring rechts',13.5,'middle')
w('+12V',(446,130),(680,130)); w('+12V',(570,130),(570,175)); dot(570,130,'+12V')
raw(''); ends.append((570,175,'+12V'))
raw(f'<rect x="535" y="175" width="70" height="26" style="fill:var(--v12)"/>'); T(570,193,'+12 V',14,'middle',700,'var(--bg)')
box(680,105,850,200,'U1','Spannungswandler MP1584','auf 5,0 V einstellen')
pin('U1','IN+',680,130,'+12V','L'); pin('U1','IN−',680,170,'GND','L'); pin('U1','OUT+',850,130,'+5V','R'); pin('U1','OUT−',850,170,'GND','R')
w('GND',(680,170),(645,170),(645,190)); gnd(645,190); w('GND',(850,170),(890,170),(890,190)); gnd(890,190)
w('+5V',(850,130),(930,130)); tag(930,130,'+5V',1,'+5 V')

# ---- Steuerung ----
T(60,274,'Steuerung',20,w=700)
box(560,335,760,945,'U2','ESP32 DevKit','WROOM-32, 30 Pins')
pin('U2','VIN',560,365,'+5V','L'); pin('U2','GND',560,405,'GND','L'); pin('U2','3V3',560,475,'3V3','L')
w('+5V',(560,365),(500,365)); tag(500,365,'+5V',-1,'+5 V')
w('GND',(560,405),(520,405),(520,425)); gnd(520,425); w('3V3',(560,475),(500,475)); tag(500,475,'3V3',-1,'3,3 V')
box(130,525,310,745,'S1','Drehgeber KY-040','mit Taster')
for p,g,y in(('CLK','GPIO 32',555),('DT','GPIO 33',595),('SW','GPIO 14',635)):
    pin('S1',p,310,y,p,'R'); pin('U2',g,560,y,p,'L'); w(p,(310,y),(560,y))
pin('S1','+',310,675,'3V3','R'); w('3V3',(310,675),(350,675)); tag(350,675,'3V3',1,'3,3 V')
pin('S1','GND',310,715,'GND','R'); w('GND',(310,715),(350,715),(350,735)); gnd(350,735)
raw('<rect x="590" y="664" width="140" height="42" rx="3" fill="none" stroke="currentColor" stroke-dasharray="5 4"/>'); T(660,682,'USB: nur ohne',13.5,'middle'); T(660,699,'Netzteil anstecken',13.5,'middle')

# ---- Motor ----
T(910,274,'Motor',20,w=700)
box(910,335,1090,655,'U3','Motortreiber TMC2209','mit Kühlkörper')
for p,g,y in(('STEP','GPIO 26',365),('DIR','GPIO 25',405),('EN','GPIO 27',445)):
    pin('U3',p,910,y,p,'L'); pin('U2',g,760,y,p,'R'); w(p,(760,y),(910,y))
for p,y in(('VIO',500),('MS1',530),('MS2',560)): pin('U3',p,910,y,'3V3','L'); w('3V3',(910,y),(870,y))
w('3V3',(870,500),(870,560)); w('3V3',(870,530),(845,530)); dot(870,530,'3V3'); tag(845,530,'3V3',-1,'3,3 V')
pin('U3','GND1',910,615,'GND','L','GND'); w('GND',(910,615),(870,615),(870,630)); gnd(870,630)
pin('U3','VM',1090,365,'+12V','R'); w('+12V',(1090,365),(1290,365)); tag(1290,365,'+12V',1,'+12 V')
pin('U3','GND2',1090,405,'GND','R','GND'); w('GND',(1090,405),(1130,405),(1130,420)); gnd(1130,420)
w('+12V',(1200,365),(1200,393)); dot(1200,365,'+12V'); w('GND',(1200,402),(1200,425)); gnd(1200,425)
raw('<line x1="1182" y1="393" x2="1218" y2="393" stroke="currentColor" stroke-width="3"/><path d="M1182 405q18 -7 36 0" fill="none" stroke="currentColor" stroke-width="3"/>'); T(1168,389,'+',16,'middle',700)
pins['C1.+']=(1200,393,'+12V'); pins['C1.−']=(1200,402,'GND')
T(1230,398,'C1  100 µF, 35 V',16,w=700); T(1230,417,'direkt am Treiber',13.5)
box(1210,480,1380,655,'M1','Schrittmotor NEMA 17')
for p,y in(('1A',505),('1B',545),('2A',590),('2B',630)):
    pin('U3',p,1090,y,'M_'+p,'R'); pin('M1',p,1210,y,'M_'+p,'L'); w('M_'+p,(1090,y),(1210,y))
for y,t in((505,'Spule 1'),(590,'Spule 2')):
    raw(f'<path d="M1245 {y}h20'+'a5 5 0 0 1 0 10'*4+'h-20" fill="none" stroke="currentColor" stroke-width="2"/>'); T(1285,y+25,t,14)

# ---- Kamera ----
def opto(ref,name,y,g,rr,na,nk,net4):
    box(910,y-25,1050,y+65,ref,name)
    pin(ref,'1',910,y,na,'L'); pin(ref,'2',910,y+40,'GND','L'); pin(ref,'4',1050,y,net4,'R'); pin(ref,'3',1050,y+40,'K_SCHAFT','R')
    raw(f'<path d="M928 {y}h22v12M950 {y+28}v12h-22" fill="none" stroke="currentColor" stroke-width="1.8"/><polygon points="941,{y+12} 959,{y+12} 950,{y+27}" fill="none" stroke="currentColor" stroke-width="1.8"/><line x1="941" y1="{y+28}" x2="959" y2="{y+28}" stroke="currentColor" stroke-width="2"/>')
    raw(f'<path d="M966 {y+15}l12 0m-4 -3l4 3l-4 3M966 {y+24}l12 0m-4 -3l4 3l-4 3" fill="none" stroke="currentColor" stroke-width="1.3"/>')
    raw(f'<path d="M992 {y+8}v24M992 {y+15}l16 -15h24M992 {y+25}l16 15h24M1001 {y+38}l7 2l-3 -7" fill="none" stroke="currentColor" stroke-width="1.8"/>')
    pin('U2',g,760,y,na+'_IO','R'); w(na+'_IO',(760,y),(800,y)); w(na,(850,y),(910,y))
    raw(f'<rect x="800" y="{y-9}" width="50" height="18" style="fill:var(--part);stroke:currentColor" stroke-width="2"/>'); T(825,y-16,f'{rr}  220 Ω',14,'middle',700)
    pins[rr+'.1']=(800,y,na+'_IO'); pins[rr+'.2']=(850,y,na)
    w('GND',(910,y+40),(880,y+40),(880,y+55)); gnd(880,y+55)
opto('U4','PC817 Auslöser',750,'GPIO 18','R1','AUSL',0,'K_SPITZE')
opto('U5','PC817 Fokus',885,'GPIO 19','R2','FOK',0,'K_RING')
box(1210,725,1380,950,'J2','Klinkenbuchse','3,5 mm stereo, M8')
for i,t in enumerate(('Kabel zur Kamera:','3,5 auf 2,5 mm,','stereo, 3-polig')): T(1295,800+i*19,t,14,'middle',700 if i==0 else 400)
pin('J2','Spitze',1210,750,'K_SPITZE','L','Spitze (Auslöser)'); pin('J2','Ring',1210,885,'K_RING','L','Ring (Fokus)'); pin('J2','Schaft',1210,925,'K_SCHAFT','L','Schaft')
w('K_SPITZE',(1050,750),(1210,750)); w('K_RING',(1050,885),(1210,885)); w('K_SCHAFT',(1050,925),(1210,925)); w('K_SCHAFT',(1050,790),(1110,790),(1110,925)); dot(1110,925,'K_SCHAFT')
T(1295,975,'Schaft nicht mit GND verbinden',14,'middle',700)
# Schriftfeld
raw('<rect x="60" y="835" width="410" height="110" fill="none" stroke="currentColor" stroke-width="2"/><line x1="60" y1="875" x2="470" y2="875" stroke="currentColor"/>')
T(74,861,'Foto-Drehteller, Schaltplan',18,w=700); T(74,899,'Alle GND-Symbole sind miteinander verbunden.',14); T(74,918,'Punkt = verbunden. Kreuzung ohne Punkt = nicht verbunden.',14); T(74,937,'Stand 23.12.2026, noch nicht aufgebaut',14)

# ---- Prüfung ----
def seg(ws): return [(n,a,b) for n,p in ws for a,b in zip(p,p[1:])]
S=seg(wires); err=[]
def on(q,a,b): return min(a[0],b[0])<=q[0]<=max(a[0],b[0]) and min(a[1],b[1])<=q[1]<=max(a[1],b[1]) and (a[0]==b[0]or a[1]==b[1])
for n,a,b in S:
    if a[0]!=b[0] and a[1]!=b[1]: err.append(('schräg',n,a,b))
pts=[(k,v[:2],v[2]) for k,v in pins.items()]+[('Ende',e[:2],e[2]) for e in ends]
for k,q,n in pts:
    t={m for m,a,b in S if on(q,a,b)}
    if t!={n}: err.append(('Pin',k,q,n,t))
for n,p in wires:
    for q in(p[0],p[-1]):
        if not any(q==x[1] for x in pts) and sum(1 for m,a,b in S if on(q,a,b))<2: err.append(('offen',n,q))
        for m,a,b in S:
            if m!=n and on(q,a,b): err.append(('Kurzschluss',n,m,q))
cross=[(n,m) for i,(n,a,b) in enumerate(S) for m,x,y in S[i+1:] if n!=m and a[1]==b[1] and x[0]==y[0] and min(a[0],b[0])<=x[0]<=max(a[0],b[0]) and min(x[1],y[1])<=a[1]<=max(x[1],y[1]) or n!=m and a[0]==b[0] and x[1]==y[1] and min(x[0],y[0])<=a[0]<=max(x[0],y[0]) and min(a[1],b[1])<=x[1]<=max(a[1],b[1])]
# Zusammenhang der Netze ohne benannte Versorgungen
nets={}
for k,(x,y,n) in pins.items(): nets.setdefault(n,set()).add(k)
soll={ # aus den Bauschritten abgeschrieben
 '12V_EIN':'J1.Mitte F1.1','12V_F':'F1.2 D1.A','+12V':'D1.K U1.IN+ U3.VM C1.+','+5V':'U1.OUT+ U2.VIN',
 '3V3':'U2.3V3 U3.VIO U3.MS1 U3.MS2 S1.+','GND':'J1.Hülse U1.IN− U1.OUT− U2.GND U3.GND1 U3.GND2 C1.− S1.GND U4.2 U5.2',
 'STEP':'U2.GPIO_26 U3.STEP','DIR':'U2.GPIO_25 U3.DIR','EN':'U2.GPIO_27 U3.EN','CLK':'U2.GPIO_32 S1.CLK','DT':'U2.GPIO_33 S1.DT','SW':'U2.GPIO_14 S1.SW',
 'AUSL_IO':'U2.GPIO_18 R1.1','AUSL':'R1.2 U4.1','FOK_IO':'U2.GPIO_19 R2.1','FOK':'R2.2 U5.1','K_SPITZE':'U4.4 J2.Spitze','K_RING':'U5.4 J2.Ring','K_SCHAFT':'U4.3 U5.3 J2.Schaft',
 **{'M_'+p:f'U3.{p} M1.{p}' for p in('1A','1B','2A','2B')}}
soll={k:{x.replace('_',' ') for x in v.split()} for k,v in soll.items()}
for n in soll.keys()|nets.keys():
    if soll.get(n)!=nets.get(n): err.append(('Netz',n,soll.get(n),nets.get(n)))
print(len(pins),'Pins',len(nets),'Netze, Kreuzungen:',cross,'Fehler:',err)
if err: sys.exit(1)
svg='<svg viewBox="40 10 1385 980" role="img" aria-label="Schaltplan des Foto-Drehtellers: 12 Volt über Sicherung und Diode zu Motortreiber und Spannungswandler, ESP32 steuert Treiber, Drehgeber und zwei Optokoppler zur Kamera" font-family="Barlow, Arial, sans-serif">'+''.join(out)+'</svg>'
rows=[('Strombuchse, Mittelstift (+)','Sicherung F1','dick'),('Sicherung F1','Diode D1, Seite ohne Ring','dick'),('Diode D1, Ringseite','Treiber VM, Wandler IN+, Kondensator Plus','dick'),('Strombuchse, Hülse (−)','GND','dick'),('Wandler OUT+ (5,0 V)','ESP32 VIN','dick'),('Wandler IN− und OUT−','GND','dick'),('Kondensator Minus (Streifen)','GND am Treiber','kurz'),
('ESP32 GPIO 26','Treiber STEP','dünn'),('ESP32 GPIO 25','Treiber DIR','dünn'),('ESP32 GPIO 27','Treiber EN','dünn'),('ESP32 3V3','Treiber VIO, MS1, MS2 und Drehgeber +','dünn'),('Treiber 1A und 1B','Motor, Spule 1','Motorkabel'),('Treiber 2A und 2B','Motor, Spule 2','Motorkabel'),
('ESP32 GPIO 32','Drehgeber CLK','Steckkabel'),('ESP32 GPIO 33','Drehgeber DT','Steckkabel'),('ESP32 GPIO 14','Drehgeber SW','Steckkabel'),
('ESP32 GPIO 18','R1 220 Ω, dann U4 Pin 1','dünn'),('ESP32 GPIO 19','R2 220 Ω, dann U5 Pin 1','dünn'),('U4 Pin 2 und U5 Pin 2','GND','dünn'),('U4 Pin 4','Klinkenbuchse Spitze','dünn'),('U5 Pin 4','Klinkenbuchse Ring','dünn'),('U4 Pin 3 und U5 Pin 3','Klinkenbuchse Schaft','dünn'),('Klinkenbuchse','Olympus E-M1 Mark II, 2,5-mm-Buchse für den Fernauslöser','Klinkenkabel 3,5 auf 2,5 mm, 3-polig'),('ESP32, Treiber (beide) und Drehgeber GND','GND','dünn, Treiber dick')]
tb=''.join('<tr>'+''.join(f'<td>{html.escape(x)}</td>' for x in r)+'</tr>' for r in rows)
page=f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Schaltplan Foto-Drehteller</title>
<meta name="claude:search" content="Schaltplan für einen motorisierten Foto-Drehteller mit ESP32, TMC2209, NEMA-17-Schrittmotor, Drehgeber und Kameraauslösung über Optokoppler. Zeigt eine große Zeichnung mit farbigen Versorgungsleitungen, darunter eine Verbindungsliste zum Löten und Hinweise zum ersten Einschalten. Auch: Verdrahtungsplan, Stromlaufplan.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#15171a);--ink:light-dark(#14161a,#eceef0);--part:light-dark(#fff3c9,#3a3524);--v12:light-dark(#c62020,#ff7a70);--v5:light-dark(#b45300,#ffab4d);--v3:light-dark(#1b5fc4,#7db4ff);--gnd:light-dark(#14161a,#eceef0);--sig:light-dark(#14161a,#eceef0);--line:light-dark(#d5d7da,#3b3f45)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 Barlow,Arial,sans-serif;overflow-x:clip}}
main{{max-width:1440px;margin:auto;padding:28px 16px 56px}}
h1{{font-size:clamp(30px,4vw,42px);line-height:1.05;margin:0 0 10px}}h2{{font-size:25px;line-height:1.15;margin:40px 0 12px}}p{{margin:0;max-width:68ch}}
figure{{margin:22px 0 0;overflow-x:auto;border:1.5px solid var(--ink)}}svg{{display:block;width:100%;min-width:1120px;height:auto;color:var(--ink)}}
table{{border-collapse:collapse;width:100%;font-size:16px}}th,td{{text-align:left;padding:8px 14px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}}th{{border-bottom:2px solid var(--ink)}}
ul{{margin:0;padding-left:20px;max-width:75ch}}li{{margin:0 0 8px}}
@media(max-width:600px){{table{{font-size:15px}}th,td{{padding-right:8px}}}}
</style></head><body><main>
<h1>Schaltplan Foto-Drehteller</h1>
<p>Geplant, aber noch nicht aufgebaut oder getestet. Weicht der Aufdruck oder das Datenblatt deiner Module ab, gilt das Modul.</p>
<figure tabindex="0" aria-label="Schaltplan, seitlich scrollbar">{svg}</figure>
<h2>Alle Verbindungen zum Löten</h2>
<table><thead><tr><th>Von</th><th>Nach</th><th>Leitung</th></tr></thead><tbody>{tb}</tbody></table>
<p style="margin-top:12px">Dick ist Litze mit 0,5 mm², dünn mit 0,14 mm².</p>
<h2>Vor dem ersten Einschalten</h2>
<ul>
<li>Miss bei gezogenem Netzteil, dass zwischen Plus und GND kein Kurzschluss besteht.</li>
<li>Stell den Wandler auf 5,0 V ein, bevor ESP32 und Treiber eingesteckt sind.</li>
<li>Versorge den Drehgeber mit 3,3 V, nicht mit 5 V. Sonst liegt an den Eingängen des ESP32 zu viel Spannung an.</li>
<li>Stell den Motorstrom höchstens auf die Hälfte des Nennstroms vom Etikett, nie über 0,7 A. Ist das Etikett nicht lesbar, nimm 0,3 A.</li>
<li>Zieh das Motorkabel nie unter Spannung ab, das kann den Treiber zerstören.</li>
<li>Steck USB und das 12-V-Netzteil nie gleichzeitig an.</li>
</ul>
<h2>Andere Aufdrucke auf den Modulen</h2>
<ul>
<li>ESP32: GPIO 26 heißt auf vielen Boards D26 oder nur 26.</li>
<li>Motortreiber: Statt 1A, 1B, 2A, 2B steht manchmal A1, A2, B1, B2 darauf. Ein Spulenpaar gehört an die beiden A-Anschlüsse, das andere an die beiden B-Anschlüsse. VIO heißt auch VDD.</li>
<li>Die übrigen Treiberpins, etwa PDN/UART und CLK, sind hier nicht beschaltet. Sieh im Datenblatt deines Moduls nach, ob sie offen bleiben dürfen.</li>
<li>Motor: Zwei Adern mit Durchgang gehören zu einer Spule.</li>
</ul>
</main></body></html>'''
open(sys.argv[1],'w',encoding='utf-8').write(page)

# Optional: dieselbe Zeichnung als einzelne SVG-Datei mit hellen Farben, z. B. für die README
if len(sys.argv)>2:
    import re
    svg=re.search(r'<svg.*?</svg>',page,re.S).group(0)
    hell=dict(re.findall(r'--(\w+):light-dark\(([^,]+),',page))
    svg=re.sub(r'var\(--(\w+)\)',lambda m:hell[m.group(1)],svg)
    x,y,w,h=re.search(r'viewBox="([^"]+)"',svg).group(1).split()
    kopf=re.match(r'<svg[^>]*>',svg).group(0)
    neu=kopf.replace('<svg',f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" color="{hell["ink"]}"',1)
    svg=neu+f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{hell["bg"]}"/>'+svg[len(kopf):]
    open(sys.argv[2],'w',encoding='utf-8').write(svg)
