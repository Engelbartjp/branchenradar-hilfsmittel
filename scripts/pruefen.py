#!/usr/bin/env python3
"""Prüft docs/index.html vor dem Veröffentlichen. Ende mit OK oder Liste der Fehler (Exit 1).
Aufruf: python3 scripts/pruefen.py --heute JJJJ-MM-TT"""
import argparse,datetime as dt,json,pathlib,re,sys
a=argparse.ArgumentParser();a.add_argument('--heute',required=True);a.add_argument('--ohne-browser',action='store_true');a=a.parse_args()
heute=dt.date.fromisoformat(a.heute);W=pathlib.Path(__file__).resolve().parent.parent;P=W/'docs/index.html'
s=P.read_text(encoding='utf8');F=[]
def f(x):F.append(x)
def block(i):
    m=re.search(r'<script type="application/json" id="%s">(.*?)</script>'%i,s,re.S)
    if not m:f(f'Block {i} fehlt');return []
    try:return json.loads(m[1])
    except Exception as e:f(f'Block {i}: kein gültiges JSON ({e})');return []
def datum(x,wo):
    try:return dt.date.fromisoformat(x)
    except Exception:f(f'{wo}: Datum {x!r} ungültig')
def url(u,wo,leer=False):
    if u=='' and leer:return
    if not re.match(r'https://[^\s"<>]+$',u):f(f'{wo}: Link {u!r} ungültig')
N,NEU,D,V,VT=block('news'),block('neu'),block('fristen-daten'),block('verfahren-daten'),block('vertraege-daten')
if '—' in s or '–' in s:f('Gedankenstrich gefunden')
if 'name="robots" content="noindex"' not in s:f('noindex fehlt')
if not 5<=len(N)<=10:f(f'{len(N)} Meldungen, erlaubt sind 5 bis 10')
for n in N:
    w='Meldung '+str(n.get('t','?'))[:40]
    for k in 'deatxbqs':
        if not n.get(k):f(f'{w}: Feld {k} fehlt')
    d=datum(n.get('d',''),w)
    if d and d>heute:f(f'{w}: Datum liegt in der Zukunft')
    if n.get('e') not in('EU','Bund','Sachsen','Kassen'):f(f'{w}: Ebene falsch')
    if n.get('s') not in('Gilt','Beschlossen','Geplant'):f(f'{w}: Stand falsch')
    if set(n.get('a',[]))-{'Laden','Werkstatt','Reha','Homecare'}:f(f'{w}: Bereich falsch')
    if len(n.get('t',''))>80:f(f'{w}: Titel über 80 Zeichen')
    if len(n.get('x',''))>560:f(f'{w}: Text über 560 Zeichen')
    if len(n.get('b',''))>300:f(f'{w}: Einordnung über 300 Zeichen')
    for q in n.get('q',[]):url(q[1],w,True)
    if not any(q[1] for q in n.get('q',[])):f(f'{w}: keine verlinkte Quelle')
if NEU:
    d=datum(NEU.get('stand',''),'neu')
    if d!=heute:f('neu.stand ist nicht das heutige Datum')
    if not 1<=len(NEU.get('punkte',[]))<=3:f('neu.punkte: 1 bis 3 Sätze')
t=[datum(r[0],'Frist') for r in D]
if None not in t and t!=sorted(t):f('Fristen nicht nach Datum sortiert')
if sum(1 for x in t if x and x<heute)>2:f('Mehr als 2 vergangene Fristen, ältere entfernen')
if sum(1 for r,x in zip(D,t) if x and x>=heute and r[4])<3:f('Weniger als 3 künftige Fristen für den Seitenkopf')
for r in D:url(r[3],'Frist '+r[2][:30])
for r in V:
    if sum(x[2]=='c' for x in r[3])!=1:f(f'Verfahren {r[1]}: genau ein nächster Schritt nötig')
for r in VT:url(r[4],'Vertrag '+r[0])
if not F and not a.ohne_browser:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b=p.chromium.launch()
            for w in(1280,820,390):
                c=b.new_page(viewport={'width':w,'height':900});er=[];c.on('pageerror',lambda e:er.append(str(e)));c.goto(P.as_uri(),wait_until='load',timeout=60000);c.wait_for_timeout(600)
                if er:f(f'{w}px: Skriptfehler {er[:2]}')
                if c.evaluate('document.documentElement.scrollWidth')>w:f(f'{w}px: Seite ist zu breit')
                if c.locator('#list article').count()!=len(N):f(f'{w}px: Meldungen werden nicht alle gezeigt')
                if c.locator('.plot svg').count()!=5:f(f'{w}px: Grafik fehlt')
                c.screenshot(path=f'/tmp/branchenradar-{w}.png',full_page=True)
            b.close()
    except ImportError:f('Playwright fehlt: pip install playwright --break-system-packages und playwright install chromium')
print('\n'.join('FEHLER '+x for x in F) if F else 'OK');sys.exit(bool(F))
