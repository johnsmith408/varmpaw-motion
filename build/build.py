import itertools, json, os, re, html
from data import PRODUCTS, CDN, STEP, HEX, HT, HW, HCUT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BY = {p["handle"]: p for p in PRODUCTS}
E = html.escape

def variants(p):
    opts = p["options"]; out = []
    si = next((i for i, o in enumerate(opts) if o[1] == "size"), None)
    for i, combo in enumerate(itertools.product(*[o[2] for o in opts])):
        pr = p["price"]
        if isinstance(pr, list): pr = pr[opts[si][2].index(combo[si])]
        out.append({"id": p["first"] + i * STEP, "o": list(combo), "p": pr})
    return out

def minp(p): return min(p["price"]) if isinstance(p["price"], list) else p["price"]
def mins(p):
    s = p.get("sep");  return (min(s) if isinstance(s, list) else s) if s else None
def url(h): return f"/p/{h}/"
def thumb(p, w=600): return p["images"][0].replace("width=1100", f"width={w}")

LOGO = '<svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><ellipse cx="16" cy="21" rx="7" ry="6"/><ellipse cx="7" cy="13" rx="3" ry="4"/><ellipse cx="25" cy="13" rx="3" ry="4"/><ellipse cx="12" cy="7" rx="3" ry="4"/><ellipse cx="20" cy="7" rx="3" ry="4"/></svg>'
BAGSVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>'
NAV = '<nav class="nav"><a href="/p/antidragsele/">Sele</a><a href="/p/lugnande-hundbadd/">Sömn</a><a href="/p/vinterpromenad-paketet/">Vinter</a><a href="/#paket">Paket</a><a href="/#alla">Alla produkter</a></nav>'
def header(solid=False):
    return f'<header class="hdr{" solid" if solid else ""}"><a class="logo" href="/">{LOGO}Varmpaw</a>{NAV}<button class="bag" aria-label="Öppna varukorgen">{BAGSVG}<span class="lbl">Varukorg</span> <span class="n">0</span></button></header>'

def head(title, desc, theme="#141414", extra=""):
    return f'''<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="theme-color" content="{theme}">
<link rel="preload" href="https://fonts.gstatic.com/s/schibstedgrotesk/v7/Jqz55SSPQuCQF3t8uOwiUL-taUTtap9Gayo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://cdn.shopify.com"><link rel="stylesheet" href="/assets/site.css">{extra}</head><body>'''

def marquee(words):
    s = "".join(f"<span>{E(w)}</span>" for w in words * 2)
    return f'<div class="marq" aria-hidden="true"><div>{s}</div></div>'

FOOT = f'''<footer><div class="wrap"><div class="big">Varmpaw</div><div class="cols">
<div><h4>Promenad</h4><a href="/p/antidragsele/">Antidragsele</a><a href="/p/vardagskoppel/">Vardagskoppel</a><a href="/p/led-hundsele/">LED-hundsele</a><a href="/p/vinterjacka/">Vinterjacka</a></div>
<div><h4>Sömn & hem</h4><a href="/p/lugnande-hundbadd/">Lugnande hundbädd</a><a href="/p/extra-overdrag/">Extra överdrag</a><a href="/p/tasstvatt/">Tasstvätt</a><a href="/p/palsvardshandskar/">Pälsvårdshandskar</a></div>
<div><h4>Paket</h4><a href="/p/lugn-hund-paketet/">Lugn hund-paketet</a><a href="/p/vinterpromenad-paketet/">Vinterpromenad-paketet</a><a href="/p/promenadpaketet/">Promenadpaketet</a><a href="/p/matpaketet/">Matpaketet</a><a href="/p/rent-hem-paketet/">Rent hem-paketet</a></div>
<div><h4>Kundservice</h4><a href="https://t0zt25-ew.myshopify.com/policies/refund-policy">Returer</a><a href="https://t0zt25-ew.myshopify.com/policies/shipping-policy">Frakt</a><a href="https://t0zt25-ew.myshopify.com/policies/privacy-policy">Integritet</a><a href="https://t0zt25-ew.myshopify.com/policies/terms-of-service">Villkor</a></div>
</div><div class="bot"><span>© 2026 Varmpaw. Lugnare vardag för svenska hundar.</span><span>Kort · Klarna · Apple Pay · Google Pay</span></div></div></footer>'''

GUAR = '<div class="guar rv"><div><b>30 dagars öppet köp</b><small>Byt eller returnera</small></div><div><b>Fri frakt</b><small>Över 499 kr</small></div><div><b>Säker kassa</b><small>Shopify Payments</small></div><div><b>Klarna</b><small>Betala senare</small></div></div>'

def faq_html(items):
    return '<div class="faq">' + "".join(f'<div class="q"><button>{E(q)}<span>+</span></button><div class="a"><div><p>{E(a)}</p></div></div></div>' for q, a in items) + "</div>"

def pcard(p):
    sep = mins(p)
    dots = ""
    co = next((o for o in p["options"] if o[1] == "color"), None)
    if co and len(co[2]) > 1: dots = '<div class="dots">' + "".join(f'<i style="background:{HEX.get(v,"#ccc")}"></i>' for v in co[2]) + "</div>"
    tag = f'<span class="tag">{E(p["tag"])}</span>' if p.get("tag") else ""
    fr = "från " if isinstance(p["price"], list) else ""
    s = f"<s>{sep} kr</s>" if sep else ""
    return f'<a class="pc tilt rv" href="{url(p["handle"])}"><div class="im">{tag}<img src="{thumb(p)}" alt="{E(p["short"])}" loading="lazy"></div><div class="tx"><h3>{E(p["short"])}</h3><div class="pr">{fr}{minp(p)} kr {s}</div>{dots}</div></a>'

def pdp(p):
    vs = variants(p)
    opts = [{"name": o[0], "kind": o[1], "values": o[2]} for o in p["options"]]
    if p.get("start"):
        co = p["options"][0][2]; i = co.index(p["start"]); opts[0]["values"] = co[i:] + co[:i]
        p["options"][0] = (p["options"][0][0], "color", opts[0]["values"])
    data = {"title": p["title"], "img": thumb(p, 200), "options": opts, "variants": vs, "word": p.get("word", ""),
            "theme": p["theme"], "themes": p.get("themes"), "words": p.get("words"), "cut": p.get("cut"),
            "sep": p.get("sep"), "sizeHint": p.get("sizeHint", "")}
    th = p["theme"]
    style = ";".join(f"--{k}:{v}" for k, v in th.items())
    cut = bool(p.get("cut"))
    first_img = p["cut"][opts[0]["values"][0]] if cut else p["images"][0]
    # option ui
    oh = ""
    for o in opts:
        if o["kind"] == "color" and len(o["values"]) == 1: continue
        if o["kind"] == "color":
            btns = "".join(f'<button data-v="{E(v)}" style="background:{HEX.get(v,"#ccc")}" aria-label="{E(v)}"></button>' for v in o["values"])
            oh += f'<div class="opt"><div class="lab">{E(o["name"])} <span data-lab="{E(o["name"])}"></span></div><div class="sw" data-opt="{E(o["name"])}">{btns}</div></div>'
        else:
            btns = "".join(f'<button data-v="{E(v)}">{E(v)}</button>' for v in o["values"])
            oh += f'<div class="opt"><div class="lab">{E(o["name"])} <span data-lab="{E(o["name"])}"></span></div><div class="sz" data-opt="{E(o["name"])}">{btns}</div></div>'
    checks = "".join(f"<li>{E(c)}</li>" for c in p["checks"])
    sepblock = '<s class="sep" id="sep"></s><span class="save" id="save"></span>' if p.get("sep") else ""
    thumbs = "".join(f'<button data-src="{im}" aria-label="Bild {i+1}"><img src="{im.replace("width=1100","width=160")}" alt="" loading="lazy"></button>' for i, im in enumerate(p["images"]))
    hx = p["hex"]; ch = p["chips"]
    title_html = E(p["title"]) + (f'<br><span style="font-size:.45em;letter-spacing:-.02em;font-weight:700;opacity:.85">{E(p["sub"])}</span>' if p.get("sub") else "")
    crumbs = f'<a class="crumb" href="/">Varmpaw</a> <span style="opacity:.5">/</span> <a class="crumb" href="/#alla">{E(p["cat"])}</a>'

    feats = "".join(f'<div class="f tilt rv"><div class="ic z">{i+1}</div><h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in enumerate(p["feats"]))
    steps = "".join(f'<div class="step tilt rv"><div class="n">0{i+1}</div><h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in enumerate(p["steps"]))
    st_h, st_p, st_img = p["story"]
    ring = "".join(f'<figure><img src="{im.replace("width=1100","width=600")}" alt="" loading="lazy" draggable="false"></figure>' for im in (p["images"] * 2)[:max(6, len(p["images"]))])

    inc = ""
    if p.get("includes"):
        cards = ""
        for j, (h, name, price, gift) in enumerate(p["includes"]):
            q = BY.get(h)
            im = thumb(q) if q else p["images"][min(j + 1, len(p["images"]) - 1)].replace("width=1100", "width=600")
            g = '<span class="gift">På köpet</span>' if gift else ""
            tag = "a" if q else "div"; href = f' href="{url(h)}"' if q else ""
            cards += f'<{tag} class="incard tilt rv"{href}><div class="im"><img src="{im}" alt="{E(name)}" loading="lazy"></div>{g}<div class="tx"><b>{E(name)}</b><small>{E(price)}</small></div></{tag}>'
        inc = f'''<section class="sec sandbg" id="ingar"><div class="wrap"><div class="rv"><div class="eyebrow">Detta ingår</div><h2 class="h2">{len(p["includes"])} delar. Ett pris.</h2></div>
<div class="inc">{cards}</div><div class="valbar rv"><span>Köpt separat <s id="valSep"></s></span><span>I paketet <b id="valNow"></b></span></div></div></section>'''

    cross = "".join(pcard(BY[h]) for h in p["cross"] if h in BY)
    faq = faq_html(p["faq"])
    mq = marquee([p["short"], p["feats"][0][0], p["feats"][1][0], "Fri frakt över 499 kr", "30 dagars öppet köp"])
    hint = E(p.get("sizeHint", "")) if any(o["kind"] == "size" for o in opts) else ""
    out = head(f'{p["title"]} – Varmpaw', p["lead"][:155], th["bgB"])
    out += f'''{header()}
<section class="pdp themed" style="{style}"><div class="grain"></div><div class="bigword pre" id="bigword" aria-hidden="true"></div>
<div class="pgrid">
 <div><div class="scene"><div class="card3d{' cut' if cut else ''}" id="card3d"><div class="face prod" id="face"><img id="mainImg" src="{first_img}" alt="{E(p["title"])}" width="1000" height="1000"></div><div class="floor"></div>
  <div class="hexb h1"><div><b>{E(hx[0])}</b>{E(hx[1])}</div></div><span class="chip3d a">{E(ch[0])}</span><span class="chip3d b">{E(ch[1])}</span></div></div>
  <div class="thumbs" id="thumbs">{thumbs}</div></div>
 <div class="info">{crumbs}<h1>{title_html}</h1><p class="lead">{E(p["lead"])}</p><ul class="checks">{checks}</ul>
  <div class="pricerow"><b id="price">{minp(p)} kr</b>{sepblock}</div><div class="vat">Inkl. moms. Fri frakt över 499 kr.</div>
  {oh}<div class="hint" id="hint">{hint}</div>
  <button class="atc" id="atc">Lägg i varukorgen</button>
  <div class="trust"><span>✓ 30 dagars öppet köp</span><span>✓ Säker kassa</span><span>✓ Betala med Klarna</span></div>
  <div class="paym"><span>VISA</span><span>Mastercard</span><span>Klarna</span><span>Apple Pay</span><span>Google Pay</span></div>
 </div></div></section>
{mq}
{inc}
<section class="sec"><div class="wrap"><div class="rv"><div class="eyebrow">Därför älskar hundägare den</div><h2 class="h2">Gjord för vardagen.</h2></div><div class="feats">{feats}</div></div></section>
<section class="sec dark"><div class="wrap split"><div class="rv"><div class="eyebrow">Så funkar det</div><h2 class="h2">{E(st_h)}</h2><p class="leadp">{E(st_p)}</p></div>
<div class="s3d"><div class="inner"><img src="{CDN}{st_img}?width=1000" alt="" loading="lazy"></div></div></div></section>
<section class="sec dark ringsec"><div class="wrap"><div class="rv" style="text-align:center"><div class="eyebrow">360°</div><h2 class="h2">Se den från alla håll.</h2></div>
<div class="ringstage"><div class="ring">{ring}</div></div><p class="ringhint">Dra för att snurra</p></div></section>
<section class="sec sandbg"><div class="wrap"><div class="rv"><div class="eyebrow">Tre steg</div><h2 class="h2">Enkelt från dag ett.</h2></div><div class="how">{steps}</div></div></section>
<section class="sec"><div class="wrap"><div class="rv"><div class="eyebrow">Passar bra ihop</div><h2 class="h2">Komplettera.</h2></div><div class="pgrid2" style="grid-template-columns:repeat(3,1fr)">{cross}</div></div></section>
<section class="sec sandbg"><div class="wrap"><div class="rv"><div class="eyebrow">Frågor</div><h2 class="h2">Bra att veta.</h2></div>{faq}{GUAR}</div></section>
{FOOT}
<div class="mbar" id="mbar"><div>{E(p["short"])}<b id="mPrice">{minp(p)} kr</b></div><button id="mAdd">Köp nu</button></div>
<script>window.PDP={json.dumps(data, ensure_ascii=False)};</script><script src="/assets/site.js" defer></script></body></html>'''
    return out

# ---------------- HOME ----------------
def scope_css(block):
    out = []
    for line in block.splitlines():
        m = re.match(r"^(\s*)([^@{}][^{]*)\{(.*)$", line)
        if not m or line.strip().startswith(("@", ":root", "0%", "20%", "40%", "50%", "to", "100%")):
            out.append(line); continue
        ind, sels, rest = m.groups()
        new = []
        for s in sels.split(","):
            s = s.strip()
            if s.startswith(".stage"): s = "#stage" + s[6:]
            elif s.startswith(".intro"): s = "#stage" + s
            else: s = "#stage " + s
            new.append(s)
        out.append(ind + ",".join(new) + "{" + rest)
    return "\n".join(out)

def home():
    old = open(os.path.join(ROOT, "build", "old_index.html"), encoding="utf-8").read().splitlines()
    hero_css = "\n".join(old[28:134])           # HERO STAGE .. before MINI CART
    mob_css = "\n".join(old[236:277])           # mobile hero rules
    hero_css = re.sub(r"/\* flyer \*/\n.*\n", "", hero_css)
    css = scope_css(hero_css) + "\n@media (max-width:860px){\n" + scope_css(mob_css) + "\n}\n#stage{--u:min(calc(100vw / 1440),calc(100vh / 900))}@media (max-width:860px){#stage{--u:calc(100vw / 390)}}"
    css += "\n#stage .info h1 a{text-decoration:none}#stage .more{display:inline-block;margin-top:12px;font-size:calc(13*var(--u));font-weight:800;color:var(--ink)}@media(max-width:860px){#stage .lbl{display:none}}"
    C = [{"id": c, "name": HW[c], "color": c, "img": HCUT[c].split("files/")[1].split("?")[0],
          "v": [46646879518927 + (["Svart","Röd","Blå","Lila","Rosa","Grön"].index(c) * 4 + k) * STEP for k in range(4)], "t": HT[c]}
         for c in ["Svart", "Röd", "Blå", "Lila", "Rosa", "Grön"]]
    hero = f'''<section class="stage intro" id="stage" aria-label="Välj färg"><div class="grain"></div><div class="frame" id="frame">
<header class="top"><a class="logo" href="/">{LOGO}Varmpaw</a>{NAV.replace('class="nav"','class="nav"')}<button class="bag" aria-label="Öppna varukorgen">{BAGSVG}<span class="lbl">Varukorg</span> <span class="n">0</span></button></header>
<div class="ship"><span>Fri frakt över <b>499 kr</b></span></div>
<div class="keys"><span><kbd>←</kbd> <kbd>→</kbd> Färg</span><span><kbd>1</kbd>–<kbd>4</kbd> Storlek</span><span><kbd>B</kbd> Köp</span></div>
<div class="word" id="word" aria-hidden="true"></div>
<div class="hex h1"><div><b>Frontring</b>minskar draget</div></div><div class="hex h2"><div><b>4</b>justerpunkter</div></div><div class="hex h3"><div><b>Reflex</b>syns i mörker</div></div>
<div class="prodWrap" id="prodWrap"><div class="floor"></div><div class="prod" id="prod"><img id="prodImg" alt="Varmpaw Antidragsele" width="754" height="686"></div></div>
<div class="info"><div class="kicker" id="kick">02 / Lingon</div><h1><a href="/p/antidragsele/">Antidragsele</a></h1>
<p>Kopplet fäster fram på bröstet. När hunden drar vänds den mjukt mot dig, så promenaden blir lugnare utan tryck mot halsen.</p>
<div class="price"><b>449 kr</b><span>inkl. moms</span></div>
<div class="sizes" id="sizes" role="group" aria-label="Storlek"><button data-s="0">S</button><button data-s="1">M</button><button data-s="2">L</button><button data-s="3">XL</button></div>
<div class="hint" id="hint">Välj storlek. Fel storlek? Byt gratis.</div>
<button class="add" id="addBtn">Lägg i varukorgen <kbd>B</kbd></button>
<div class="trust"><span>✓ 30 dagars öppet köp</span><span>✓ Klarna</span><a class="more" href="/p/antidragsele/">Läs mer →</a></div></div>
<div class="sel"><div class="thumbs" id="hthumbs"></div><div class="ctrl"><button class="arr" id="prev" aria-label="Föregående färg"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M15 5l-7 7 7 7"/></svg></button><span class="counter" id="count">02 <i>/ 06</i></span><button class="arr" id="next" aria-label="Nästa färg"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M9 5l7 7-7 7"/></svg></button></div></div>
</div><div class="prog"><i id="progBar"></i></div></section>'''

    singles = [p for p in PRODUCTS if not p.get("bundle")]
    bundles = [p for p in PRODUCTS if p.get("bundle")]
    grid = "".join(pcard(p) for p in singles)
    bgrid = "".join(pcard(p) for p in bundles[:3])
    bgrid2 = "".join(pcard(p) for p in bundles[3:])
    def world(h, title, sub, img, theme):
        st = ";".join(f"--{k}:{v}" for k, v in theme.items())
        return f'<a class="world tilt rv themed" style="{st}" href="{url(h)}"><img src="{img}" alt="" loading="lazy"><div class="wt z"><small>{E(sub)}</small><b>{E(title)}</b><span>Upptäck →</span></div></a>'
    from data import DUSK, ICE, PETROL
    worlds = (world("promenadpaketet", "Promenad", "Lugnare promenader", HCUT["Röd"], HT["Röd"])
              + world("lugn-hund-paketet", "Sömn", "Lugn hund. Hela natten.", thumb(BY["lugn-hund-paketet"], 800), DUSK)
              + world("vinterpromenad-paketet", "Vinter", "Varm, torr och synlig", thumb(BY["vinterpromenad-paketet"], 800), ICE))
    feat_lugn = BY["lugn-hund-paketet"]
    ring = "".join(f'<figure><img src="{thumb(p,600)}" alt="" loading="lazy" draggable="false"></figure>' for p in PRODUCTS[:12])

    extra = f'''<style>{css}
.worlds{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px;perspective:1300px}}
.world{{position:relative;display:block;aspect-ratio:3/4;border-radius:28px;overflow:hidden;text-decoration:none;border:2px solid #141414}}
.world img{{position:absolute;inset:8% 8% 30%;width:84%;height:62%;object-fit:contain;transform:translateZ(60px);transition:transform .9s var(--ease)}}
.world:hover img{{transform:translateZ(90px) scale(1.06)}}
.world .wt{{position:absolute;left:24px;right:24px;bottom:24px}}
.world small{{display:block;font-size:14px;font-weight:700;color:var(--sub)}}
.world b{{display:block;font-size:clamp(40px,5vw,72px);font-weight:900;letter-spacing:-.05em;line-height:.9;margin:6px 0 12px}}
.world span{{display:inline-block;background:var(--acc);color:var(--accInk);font-weight:900;font-size:14px;border-radius:999px;padding:9px 16px}}
.bighero{{display:grid;grid-template-columns:1.1fr .9fr;gap:60px;align-items:center}}
.stat{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:34px}}
.stat div{{border:2px solid #faf8f5;border-radius:20px;padding:20px}}
.stat b{{display:block;font-size:40px;font-weight:900;letter-spacing:-.04em;color:#ffe14a}}
.stat small{{font-size:14px;color:#c9c3ba}}
.btnx{{display:inline-flex;align-items:center;justify-content:center;height:58px;padding:0 30px;border-radius:999px;background:#ffe14a;color:#141414;font-weight:900;font-size:16px;text-decoration:none;margin-top:26px;transition:transform .25s var(--spring)}}
.btnx:hover{{transform:scale(1.04)}}
@media(max-width:900px){{.worlds,.bighero,.stat{{grid-template-columns:1fr}}.world{{aspect-ratio:4/3}}.world img{{inset:6% 30% 6% 6%;width:60%;height:88%}}}}
</style>'''
    out = head("Varmpaw – lugnare promenader, bättre sömn", "Varmpaw gör antidragselar, lugnande hundbäddar och vintergrejer för svenska hundar. Fri frakt över 499 kr och 30 dagars öppet köp.", "#c8261c", extra)
    out += hero
    out += marquee(["Lugnare promenader", "Bättre sömn", "Fri frakt över 499 kr", "30 dagars öppet köp", "Sex färger"])
    out += f'''<section class="sec"><div class="wrap"><div class="rv"><div class="eyebrow">Tre världar</div><h2 class="h2">Allt för en lugnare vardag.</h2><p class="leadp">Promenaden, sovplatsen och vintern. Välj var du vill börja.</p></div><div class="worlds">{worlds}</div></div></section>
<section class="sec sandbg" id="alla"><div class="wrap"><div class="rv"><div class="eyebrow">Sortimentet</div><h2 class="h2">Bästsäljare.</h2></div><div class="pgrid2">{grid}</div></div></section>
<section class="sec dark"><div class="wrap bighero"><div class="rv"><div class="eyebrow">Mest värde</div><h2 class="h2">Lugn hund.<br>Hela natten.</h2><p class="leadp">{E(feat_lugn["lead"])}</p>
<div class="stat"><div><b>4</b><small>delar i paketet</small></div><div><b>447 kr</b><small>sparar du</small></div><div><b>5</b><small>storlekar</small></div></div>
<a class="btnx" href="/p/lugn-hund-paketet/">Se Lugn hund-paketet</a></div>
<div class="s3d"><div class="inner"><img src="{thumb(feat_lugn,1000)}" alt="Lugn hund-paketet" loading="lazy"></div></div></div></section>
<section class="sec" id="paket"><div class="wrap"><div class="rv"><div class="eyebrow">Paket</div><h2 class="h2">Köp smartare.</h2><p class="leadp">Våra paket är billigare än att köpa delarna var för sig.</p></div><div class="pgrid2" style="grid-template-columns:repeat(3,1fr)">{bgrid}</div><div class="pgrid2" style="grid-template-columns:repeat(2,1fr);margin-top:18px">{bgrid2}</div></div></section>
<section class="sec dark ringsec"><div class="wrap"><div class="rv" style="text-align:center"><div class="eyebrow">Hela kollektionen</div><h2 class="h2">Snurra runt.</h2></div><div class="ringstage"><div class="ring">{ring}</div></div><p class="ringhint">Dra för att snurra</p></div></section>
<section class="sec"><div class="wrap split"><div class="rv"><div class="eyebrow">Så funkar antidragselen</div><h2 class="h2">Hunden drar.<br>Selen svänger.</h2><p class="leadp">Med kopplet i frontringen leds draget åt sidan och hunden vänder sig mot dig. Ni går i samma takt, helt utan ryck.</p><a class="btnx" href="/p/antidragsele/">Till antidragselen</a></div>
<div class="s3d"><div class="inner"><img src="{CDN}vinterpromenad-paketet-4.jpg?width=1000" alt="" loading="lazy"></div></div></div></section>
<section class="sec sandbg"><div class="wrap"><div class="rv"><div class="eyebrow">Varför Varmpaw</div><h2 class="h2">Enkla löften.</h2></div><div class="feats">
<div class="f tilt rv"><div class="ic z">1</div><h3>30 dagars öppet köp</h3><p>Fel storlek eller färg? Byt eller returnera inom 30 dagar.</p></div>
<div class="f tilt rv"><div class="ic z">2</div><h3>Fri frakt</h3><p>På alla ordrar över 499 kr inom Sverige.</p></div>
<div class="f tilt rv"><div class="ic z">3</div><h3>Säker kassa</h3><p>Betala med kort, Klarna, Apple Pay eller Google Pay.</p></div>
<div class="f tilt rv"><div class="ic z">4</div><h3>Svensk vardag</h3><p>Produkter valda för mörka vintrar, slask och långa promenader.</p></div></div></div></section>
<section class="sec"><div class="wrap"><div class="rv"><div class="eyebrow">Frågor</div><h2 class="h2">Bra att veta.</h2></div>{faq_html([("Hur snabbt skickas min order?","Vi packar och skickar så snabbt vi kan. Du får ett mejl med spårning när paketet lämnat lagret."),("Kan jag byta storlek?","Ja. Du har 30 dagars öppet köp, så du kan byta eller returnera."),("Vilka betalsätt finns?","Kort, Klarna, Apple Pay och Google Pay i Shopifys säkra kassa."),("När får jag fri frakt?","När din order är över 499 kr.")])}{GUAR}</div></section>
{FOOT}
<div class="mbar" id="mbar"><div>Antidragsele<b>449 kr</b></div><button id="mAdd">Köp nu</button></div>
<script src="/assets/site.js"></script>
<script>
(()=>{{
const CDN="{CDN}";
const C={json.dumps(C, ensure_ascii=False)};
const SZ=["S","M","L","XL"];
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const stage=$("#stage"),word=$("#word"),prod=$("#prod"),img=$("#prodImg");
let cur=1,size=-1,busy=false,timer=null,startT=0,engaged=false;const AUTO=4200;
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
C.forEach(c=>{{const i=new Image();i.src=CDN+c.img+"?width=900"}});
$("#hthumbs").innerHTML=C.map((c,i)=>`<button class="th" data-i="${{i}}" aria-label="${{c.name}}"><span class="pill">Vald</span><span class="no">0${{i+1}}</span><img src="${{CDN+c.img}}?width=200" alt=""><span class="nm">${{c.name}}</span></button>`).join("");
const setTheme=t=>{{for(const k in t)stage.style.setProperty("--"+k,t[k]);document.querySelector('meta[name=theme-color]').content=t.bgB}};
const setWord=t=>word.innerHTML=[...t.toUpperCase()].map(ch=>`<span class="l"><span>${{ch}}</span></span>`).join("");
const stag=(c,s)=>{{word.className="word "+c;$$("#word .l>span").forEach((x,i)=>x.style.transitionDelay=(i*s)+"ms")}};
function meta(){{const c=C[cur];$("#kick").textContent=`0${{cur+1}} / ${{c.name}}`;$("#count").innerHTML=`0${{cur+1}} <i>/ 06</i>`;$$("#stage .th").forEach((b,i)=>b.classList.toggle("on",i===cur))}}
function go(n){{n=(n+6)%6;if(n===cur||busy)return;busy=true;cur=n;setTheme(C[cur].t);meta();
 if(reduce){{setWord(C[cur].name);img.src=CDN+C[cur].img+"?width=900";busy=false;return restart()}}
 stag("out",16);prod.className="prod out";
 setTimeout(()=>{{setWord(C[cur].name);stag("pre",0);img.src=CDN+C[cur].img+"?width=900";prod.className="prod pre";requestAnimationFrame(()=>requestAnimationFrame(()=>{{stag("in",34);prod.className="prod in"}}));setTimeout(()=>busy=false,520)}},380);restart()}}
function restart(){{clearTimeout(timer);startT=performance.now();if(!engaged)timer=setTimeout(()=>go(cur+1),AUTO)}}
function engage(){{engaged=true;clearTimeout(timer)}}
(function tick(){{$("#progBar").style.width=(engaged?0:Math.min(1,(performance.now()-startT)/AUTO)*100)+"%";requestAnimationFrame(tick)}})();
$("#hthumbs").addEventListener("click",e=>{{const b=e.target.closest(".th");if(b){{engage();go(+b.dataset.i)}}}});
$("#prev").onclick=()=>{{engage();go(cur-1)}};$("#next").onclick=()=>{{engage();go(cur+1)}};
document.addEventListener("keydown",e=>{{if(e.target.closest("input,textarea"))return;if(e.key==="ArrowRight"){{engage();go(cur+1)}}else if(e.key==="ArrowLeft"){{engage();go(cur-1)}}else if(/^[1-4]$/.test(e.key))pick(+e.key-1);else if(e.key.toLowerCase()==="b")add()}});
let sx=null;$("#prodWrap").addEventListener("touchstart",e=>sx=e.touches[0].clientX,{{passive:true}});$("#prodWrap").addEventListener("touchend",e=>{{if(sx==null)return;const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40){{engage();go(cur+(dx<0?1:-1))}}sx=null}});
stage.addEventListener("mouseenter",()=>{{if(!engaged)clearTimeout(timer)}});stage.addEventListener("mouseleave",()=>{{if(!engaged)restart()}});
function pick(i){{size=i;engage();$$("#sizes button").forEach((b,j)=>b.classList.toggle("on",j===i));$("#hint").textContent=`Storlek ${{SZ[i]}} vald. Fel storlek? Byt gratis.`}}
$("#sizes").addEventListener("click",e=>{{const b=e.target.closest("button");if(b)pick(+b.dataset.s)}});
if(!reduce&&matchMedia("(pointer:fine)").matches){{let tx=0,ty=0,x=0,y=0;stage.addEventListener("mousemove",e=>{{const r=stage.getBoundingClientRect();tx=(e.clientX-r.left)/r.width-.5;ty=(e.clientY-r.top)/r.height-.5}});
 (function loop(){{x+=(tx-x)*.06;y+=(ty-y)*.06;$("#prodWrap").style.transform=`perspective(1200px) rotateY(${{x*18}}deg) rotateX(${{-y*12}}deg) translate(${{x*-26}}px,${{y*-18}}px)`;word.style.transform=`translate(${{x*14}}px,${{y*8}}px)`;$$("#stage .hex").forEach((h,i)=>h.style.transform=`translate(${{x*(i%2?40:-34)}}px,${{y*(i%2?24:-20)}}px)`);requestAnimationFrame(loop)}})()}}
function add(){{if(size<0){{const s=$("#sizes");s.classList.remove("shake");void s.offsetWidth;s.classList.add("shake");$("#hint").textContent="Välj en storlek först.";if(scrollY>200)scrollTo({{top:0,behavior:"smooth"}});return}}
 const c=C[cur];const l={{vid:c.v[size],title:"Varmpaw Antidragsele",sub:`${{c.color}} · ${{SZ[size]}}`,p:449,img:CDN+c.img+"?width=200"}};VP.fly(img,()=>{{VP.add(l);setTimeout(VP.open,250)}})}}
$("#addBtn").onclick=add;$("#mAdd").onclick=add;
new IntersectionObserver(([e])=>$("#mbar").classList.toggle("show",!e.isIntersecting&&e.boundingClientRect.top<0)).observe($("#addBtn"));
setTheme(C[cur].t);setWord(C[cur].name);meta();img.src=CDN+C[cur].img+"?width=900";stag("pre",0);
let done=false;const intro=()=>{{if(done)return;done=true;img.onload=null;requestAnimationFrame(()=>{{stage.classList.remove("intro");prod.style.transition="opacity .9s ease .25s, transform 1.1s cubic-bezier(.16,1,.3,1) .25s";stag("in",40);setTimeout(()=>prod.style.transition="",2000);restart()}})}};
if(img.complete)intro();else{{img.onload=intro;setTimeout(intro,1500)}}
}})();
</script></body></html>'''
    return out

if __name__ == "__main__":
    for p in PRODUCTS:
        d = os.path.join(ROOT, "p", p["handle"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(pdp(p))
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(home())
    print("built", len(PRODUCTS), "products")
