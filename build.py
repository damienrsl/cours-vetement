#!/usr/bin/env python3
"""Hub des cours vêtement : cours.json -> corps.html -> index.html (kit Tokn de base, sans gabarit).
Ajouter un cours = une entrée dans cours.json (id, titre, phrase, familles, format, duree en min, url, img facultative, mot facultatif, date AAAA-MM-JJ, mots_cles facultatifs), puis :
  python3 build.py && (cd ~/Documents/cours-vetement/hub && git add -A && git commit -m cours && git push)
Une image : 600x450 environ, < 60 Ko, dans img/. Sans image : tuile typographique (champ "mot", sinon 1er mot du titre)."""
import json, pathlib, subprocess, sys, datetime, html
ICI = pathlib.Path(__file__).resolve().parent
FAB = pathlib.Path.home() / "Documents/design-system-damien/fabrique-artefact.py"
D = json.loads((ICI / "cours.json").read_text())
AUJ = datetime.date.today()
E = lambda s: html.escape(str(s), quote=True)

def duree_txt(m):
    return f"{m} min" if m < 60 else (f"{m//60} h {m%60:02d}" if m % 60 else f"{m//60} h")

def neuf(c):
    if sum(1 for x in D["cours"] if (AUJ - datetime.date.fromisoformat(x["date"])).days <= 7) > 4: return False
    try: return (AUJ - datetime.date.fromisoformat(c["date"])).days <= 7
    except Exception: return False

def tuile(c):
    if c.get("img"):
        return f'<div class="cc-img"><img src="{E(c["img"])}" alt="" loading="lazy" decoding="async"></div>'
    mot = c.get("mot") or c["titre"].split(",")[0].split(":")[0]
    return f'<div class="cc-img cc-typo"><span>{E(mot)}</span></div>'

def carte(c, grand=False):
    ou = "Claude" if "claude.ai" in c["url"] else "Web"
    meta = (["Nouveau"] if neuf(c) else []) + [c["format"], duree_txt(c["duree"]), ou]
    meta_html = " · ".join(f'<b class="nv">{m}</b>' if m == "Nouveau" else E(m) for m in meta)
    cles = " ".join([c["titre"], c["phrase"], c["format"], " ".join(c.get("mots_cles", []))] + [F[f] for f in c["familles"]]).lower()
    return (f'<a class="cc{" cc-grand" if grand else ""}" href="{E(c["url"])}" target="_blank" rel="noopener" data-f="{" ".join(c["familles"])}" data-k="{E(cles)}" data-id="{E(c["id"])}">'
            f'{tuile(c)}<div class="cc-txt"><span class="etiquette">{meta_html}</span><h3>{E(c["titre"])}</h3><p>{E(c["phrase"])}</p>'
            + ('<span class="cc-ouvrir">Ouvrir le cours</span>' if grand else "") + '</div></a>')

def parcours_html():
    cards = []
    for p in D.get("parcours", []):
        steps = [byid[i] for i in p["etapes"] if i in byid]
        li = "".join(f'<li><a href="{E(c["url"])}" target="_blank" rel="noopener"><b>{n}</b><span>{E(c["titre"])}</span><em>{duree_txt(c["duree"])}</em></a></li>' for n, c in enumerate(steps, 1))
        cards.append(f'<div class="pc"><span class="etiquette">{len(steps)} cours · {duree_txt(sum(c["duree"] for c in steps))}</span><h3>{E(p["titre"])}</h3><p>{E(p["phrase"])}</p><ol>{li}</ol></div>')
    return ('<span class="etiquette tete-et">Par où commencer ? Quatre parcours</span><div class="pc-grille">' + "".join(cards) + "</div>") if cards else ""

F = {f["id"]: f["nom"] for f in D["familles"]}
cours = sorted(D["cours"], key=lambda c: c["date"], reverse=True)
une = [c for c in cours if c.get("une")] or cours[:2]
vrais = [c for c in cours if "outils" not in c["familles"]]
total = sum(c["duree"] for c in vrais)
byid = {c["id"]: c for c in D["cours"]}

o = [f'''<header class="hub-tete">
<span class="etiquette">Mes cours · vêtement</span>
<h1>{E(D["titre"])}</h1>
<p class="chapo">{E(D["chapo"])}</p>
<div class="compte"><div><b>{len(vrais)}</b><span>cours</span></div><div><b>{duree_txt(total)}</b><span>de lecture et de jeu</span></div><div><b>{len(F)}</b><span>rayons</span></div></div>
</header>''']
o.append('<div class="hub-une"><span class="etiquette tete-et">À la une</span><div class="une-grille">' + "".join(carte(c, True) for c in une[:2]) + "</div>" + parcours_html() + "</div>")
o.append('<div class="outils" id="outils"><input id="q" type="search" placeholder="Cherche : champion, duvet, goodyear…" aria-label="Chercher un cours" autocomplete="off">'
         '<div class="filtres" id="filtres"><button type="button" class="on" data-f="">Tout</button>'
         + "".join(f'<button type="button" data-f="{k}">{E(v)}</button>' for k, v in F.items()) + "</div></div>")
o.append('<div id="resultats" class="etagere" hidden><div class="et-tete"><span class="etiquette" id="res-titre"></span></div><div class="grille-c" id="res-grille"></div><p class="vide" id="vide" hidden>Aucun cours ne parle encore de ça. Demande-le à Claude : « fais-moi un cours sur … ».</p></div>')
for k, v in F.items():
    cs = [c for c in cours if c["familles"][0] == k]
    if not cs: continue
    o.append(f'<div class="etagere" data-et="{k}"><div class="et-tete"><span class="etiquette">{E(v)} · {len(cs)}</span></div><div class="grille-c">' + "".join(carte(c) for c in cs) + "</div></div>")
arch = []
for c in D["cours"]:
    for u in ([c["ancien"]] if c.get("ancien") else []) + c.get("anciens", []):
        arch.append(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(c["titre"])} (v1)</a>')
if arch: o.append('<div class="archives"><span class="etiquette">Premières versions</span><p>Les anciens Labs et dossiers restent consultables (les liens Claude s\'ouvrent dans ton compte) : ' + " · ".join(arch) + "</p></div>")
o.append('<p class="credits">Photos des vignettes : images des cours, Wikimedia Commons. ' + E(" · ".join(D.get("credits", []))) + f'<br>Mis à jour le {AUJ.strftime("%d/%m/%Y")}. Les cours marqués Claude s\'ouvrent dans ton compte Claude.</p>')

CSS = r"""
.hub-tete{padding:clamp(40px,7vw,96px) 0 24px;max-width:900px}
.hub-tete h1{font-family:var(--large);font-size:clamp(40px,6.4vw,84px);line-height:1;letter-spacing:-.03em;margin:14px 0 0}
.hub-tete .chapo{font-size:clamp(18px,1.7vw,23px);line-height:1.45;color:var(--texte-2);max-width:44ch;margin:18px 0 0}
.compte{display:flex;gap:clamp(18px,4vw,48px);margin-top:28px;flex-wrap:wrap}
.compte div{display:flex;flex-direction:column}
.compte b{font-family:var(--large);font-size:clamp(28px,3.4vw,44px);line-height:1;color:var(--texte)}
.compte span{font:600 14px var(--police-mono);letter-spacing:.06em;text-transform:uppercase;color:var(--texte-3);margin-top:6px}
.tete-et{display:block;margin:28px 0 12px}
.une-grille{display:grid;grid-template-columns:minmax(0,1fr);gap:14px}
@media(min-width:900px){.une-grille{grid-template-columns:repeat(2,minmax(0,1fr))}}
.outils{position:sticky;top:0;z-index:5;background:var(--fond);padding:14px 0 12px;margin-top:34px;border-bottom:1px solid var(--bord)}
#q{width:100%;box-sizing:border-box;background:var(--surf);border:1px solid var(--bord-fort);border-radius:var(--r-pilule);color:var(--texte);font:500 17px var(--police);padding:13px 20px;outline:none}
#q:focus{border-color:var(--accent)}
#q::placeholder{color:var(--texte-3)}
.filtres{display:flex;gap:8px;overflow-x:auto;padding:12px 0 2px;scrollbar-width:none}
.filtres::-webkit-scrollbar{display:none}
.filtres button{flex:0 0 auto;background:var(--surf);border:1px solid var(--bord);color:var(--texte-2);font:600 15px var(--police);padding:9px 16px;border-radius:var(--r-pilule);cursor:pointer;white-space:nowrap}
.filtres button.on{background:var(--plein);color:var(--plein-t);border-color:var(--plein)}
.etagere{margin-top:34px}
.et-tete{margin-bottom:12px}
.grille-c{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
@media(min-width:640px){.grille-c{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1080px){.grille-c{grid-template-columns:repeat(3,minmax(0,1fr))}}
.cc{display:flex;flex-direction:column;background:var(--surf);border:1px solid var(--bord);border-radius:var(--r-l);overflow:hidden;color:var(--texte);text-decoration:none;transition:border-color .2s,transform .2s}
.cc:hover{border-color:var(--bord-fort);transform:translateY(-2px)}
.cc:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.cc-img{aspect-ratio:16/9;background:var(--surf-2);overflow:hidden}
.cc-img img{width:100%;height:100%;object-fit:cover;display:block}
.cc-typo{aspect-ratio:auto;height:clamp(104px,11vw,140px);display:flex;align-items:flex-end;padding:18px 20px;box-sizing:border-box;border-bottom:1px solid var(--bord);position:relative}
.cc-typo::before{content:"";position:absolute;left:20px;top:20px;width:34px;height:3px;background:var(--accent);border-radius:2px}
.cc-typo span{font-family:var(--large);font-size:clamp(30px,3.6vw,42px);line-height:1;letter-spacing:-.02em;color:var(--texte)}
.cc-txt{padding:16px 20px 20px}
.cc-txt .etiquette{display:block}
.cc-txt .nv{color:var(--accent-texte);font-weight:700}
.cc h3{font-size:21px;line-height:1.2;margin:8px 0 6px;letter-spacing:-.01em}
.cc p{font-size:16px;line-height:1.5;color:var(--texte-2);margin:0}
.cc-grand .cc-img{aspect-ratio:16/10}
.cc-grand .cc-typo{aspect-ratio:auto;height:clamp(150px,18vw,240px)}
.cc-grand h3{font-family:var(--large);font-size:clamp(24px,2.6vw,34px);line-height:1.08}
.cc-grand p{font-size:17px}
.cc-ouvrir{display:inline-block;margin-top:16px;background:var(--accent-plein);color:#fff;font:600 16px var(--police);padding:11px 20px;border-radius:var(--r-pilule)}
.vide{color:var(--texte-2);font-size:17px}
.pc-grille{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
@media(min-width:760px){.pc-grille{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1180px){.pc-grille{grid-template-columns:repeat(4,minmax(0,1fr))}}
.pc{background:var(--surf);border:1px solid var(--bord);border-radius:var(--r-l);padding:18px 20px 14px}
.pc h3{font-size:21px;line-height:1.2;margin:8px 0 6px;letter-spacing:-.01em}
.pc p{font-size:16px;line-height:1.5;color:var(--texte-2);margin:0 0 10px}
.pc ol{list-style:none;margin:0;padding:0}
.pc li a{display:flex;gap:10px;align-items:baseline;padding:9px 0;border-top:1px solid var(--bord);color:var(--texte);text-decoration:none;font-size:16px;line-height:1.3}
.pc li a:hover span{text-decoration:underline}
.pc li b{flex:0 0 auto;font:600 14px var(--police-mono);color:var(--accent-texte)}
.pc li span{flex:1 1 auto}
.pc li em{flex:0 0 auto;font:600 13px var(--police-mono);color:var(--texte-3);font-style:normal}
.archives{margin-top:44px;font-size:15px;line-height:1.7;color:var(--texte-2)}
.archives a{color:var(--accent-texte)}
.credits{margin-top:60px;font-size:14px;line-height:1.6;color:var(--texte-3)}
"""
JS = r"""<script>(function(){
var q=document.getElementById('q'),fs=[].slice.call(document.querySelectorAll('#filtres button')),ets=[].slice.call(document.querySelectorAll('[data-et]')),
res=document.getElementById('resultats'),rg=document.getElementById('res-grille'),rt=document.getElementById('res-titre'),vide=document.getElementById('vide'),
une=document.querySelector('.hub-une'),f='';
var tous={};document.querySelectorAll('[data-et] .cc').forEach(function(a){if(!tous[a.dataset.id])tous[a.dataset.id]=a});
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'')}
function maj(){var t=norm(q.value.trim());
 if(!t&&!f){res.hidden=true;une.hidden=false;ets.forEach(function(e){e.hidden=false});return}
 une.hidden=true;ets.forEach(function(e){e.hidden=true});res.hidden=false;rg.innerHTML='';var n=0;
 Object.keys(tous).forEach(function(id){var a=tous[id];if((!f||a.dataset.f.split(' ').indexOf(f)>=0)&&norm(a.dataset.k).indexOf(t)>=0){rg.appendChild(a.cloneNode(true));n++}});
 var fn=fs.filter(function(b){return b.dataset.f===f})[0];
 rt.textContent=n+' cours'+(t?' pour « '+q.value.trim()+' »':'')+(f&&fn?' · '+fn.textContent:'');vide.hidden=n>0}
q.addEventListener('input',maj);
fs.forEach(function(b){b.onclick=function(){fs.forEach(function(x){x.classList.toggle('on',x===b)});f=b.dataset.f;maj();
 var o=document.getElementById('outils');if(window.scrollY>o.offsetTop)window.scrollTo({top:o.offsetTop,behavior:'auto'})}});
addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==q){e.preventDefault();q.focus()}});
})();</script>"""

corps = f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(D["titre"])} · cours vêtement</title>
<meta name="description" content="{E(D["chapo"])}">
<style>
/*KIT*/
{CSS}
</style></head>
<body>
<main>
{chr(10).join(o)}
</main>
{JS}
</body></html>
'''
(ICI / "corps.html").write_text(corps)
r = subprocess.run([sys.executable, str(FAB), str(ICI / "corps.html"), str(ICI / "index.html")], capture_output=True, text=True)
print(r.stdout.strip() or r.stderr[-400:])
print(len(vrais), "cours,", duree_txt(total), "+", len(cours)-len(vrais), "fiches")
