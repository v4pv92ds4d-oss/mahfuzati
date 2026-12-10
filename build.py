#!/usr/bin/env python3
"""يبني موقع «محفوظاتي الأدبية» من site.json وملفات data/*.json إلى مجلد docs/.
كل صفحة مستقلة بذاتها (CSS وJS داخلها)، فتعمل دون إنترنت ودون خادم.
الاستعمال:  python3 build.py
"""
import json, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "docs"
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ar = lambda n: str(n).translate(AR)
esc = html.escape

CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#fbfaf6,#0f1522);--ink:light-dark(#1d1a16,#ece6d8);--mut:light-dark(#6b6457,#a79f8e);--lap:#13294b;--gold:light-dark(#a87a1f,#d4a94a);--rule:light-dark(#e2d6b8,#2c3547);--row:light-dark(#fff,#141b2b);--xc:light-dark(#9a3412,#f0a27a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:17px/1.9 "Noto Naskh Arabic","Amiri",serif;overflow-x:clip}
a{color:inherit}
.head{background:var(--lap);color:#f4ead2;padding:clamp(22px,4vw,48px) max(5vw,16px) 0}
.crumb{font-size:15px;margin:0 0 10px}.crumb a{color:#f1d58e;text-decoration:none;border-bottom:1px solid #f1d58e66}
.head h1{font:700 clamp(32px,5vw,50px)/1.2 Amiri,serif;margin:0 0 6px;color:#f1d58e;text-wrap:balance}
.head p{margin:0;max-width:72ch;color:#d9cfb6;font-size:16px}
.head .meta{margin-top:8px;color:#f4ead2;font-size:15px}
.head .first{font:400 clamp(20px,2.6vw,26px)/1.8 Amiri,serif;color:#fff7e2;margin:16px 0 20px}
.head .first span{display:inline-block;margin-inline-end:2.2em}
.border{display:block;width:100%;height:30px;margin-top:14px}
.wrap{max-width:1240px;margin:0 auto;padding:0 max(3vw,16px)}
.intro{border:1px solid var(--rule);background:var(--row);margin:22px 0 0;padding:12px 16px;font-size:15.5px;color:var(--mut)}
.intro b{color:var(--ink);font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:18px 0 12px}
.bar input{flex:1 1 240px;font:16px "Noto Naskh Arabic",serif;padding:9px 14px;border:1px solid var(--rule);border-radius:6px;background:var(--row);color:var(--ink);min-height:44px}
.bar input:focus,.bar button:focus-visible,summary:focus-visible,.card:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.bar button{font:600 15px "Noto Naskh Arabic",serif;min-height:44px;padding:0 16px;border:1px solid var(--gold);background:transparent;color:var(--ink);border-radius:6px;cursor:pointer}
.bar button:hover{background:color-mix(in srgb,var(--gold) 14%,transparent)}
.bar .count{color:var(--mut);font-size:14px;white-space:nowrap}
.poem{border-top:3px double var(--gold);border-bottom:3px double var(--gold);background:var(--row);padding:10px 0}
.b{border-bottom:1px solid var(--rule)}.b:last-child{border-bottom:0}
.b summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:38px minmax(0,1fr) minmax(0,1fr) 30px;gap:0 18px;align-items:center;padding:8px 14px;font:400 21px/1.9 Amiri,serif}
.b summary::-webkit-details-marker{display:none}
.b summary:hover{background:color-mix(in srgb,var(--gold) 7%,transparent)}
.b .s{text-align:start}.b .a{text-align:end}
.num{width:30px;height:30px;border-radius:50%;border:1.5px solid var(--gold);color:var(--gold);display:grid;place-items:center;font:700 14px Amiri,serif}
.mk{width:26px;height:26px;border-radius:50%;background:color-mix(in srgb,var(--gold) 16%,transparent);color:var(--gold);display:grid;place-items:center;font-size:14px;transition:transform .2s}
.b[open] .mk{transform:rotate(180deg)}
.b[open] summary{background:color-mix(in srgb,var(--gold) 10%,transparent)}
.nomk{width:26px}
.b.x summary{color:var(--xc);background:color-mix(in srgb,var(--xc) 7%,transparent)}
.b.x .num{border-color:var(--xc);color:var(--xc);border-style:dashed}
.legend{display:inline-block;color:var(--xc);border:1px dashed var(--xc);border-radius:4px;padding:0 6px;font-size:14px}
.full{padding:6px 72px 14px 62px;font-size:16.5px;line-height:1.95}
.full p{margin:0 0 6px}
.full .src{font:600 14.5px "Noto Naskh Arabic",serif;color:var(--gold);border-bottom:1px solid var(--rule);margin:12px 0 6px;padding-bottom:2px}
.full .src:first-child{margin-top:4px}.full p:empty{display:none}
.full .q{display:block;font:400 19px/1.8 Amiri,serif;text-align:center;color:var(--gold);margin:4px 0 8px}
.tag{display:inline-block;font:13px "Noto Naskh Arabic",serif;color:var(--mut);border:1px solid var(--rule);border-radius:4px;padding:0 6px;margin:0 0 6px 6px}
.tag.z{color:var(--gold);border-color:var(--gold)}
.none{color:var(--mut);font-size:15px}
[hidden]{display:none!important}
.foot{color:var(--mut);font-size:14.5px;margin:18px 0 40px;line-height:1.8}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px;margin:8px 0 40px}
.card{display:block;text-decoration:none;background:var(--row);border:1px solid var(--rule);border-top:3px double var(--gold);border-radius:4px;padding:16px 18px}
.card:hover{border-color:var(--gold)}
.card h2{font:700 25px/1.4 Amiri,serif;margin:0;color:var(--gold)}
.card .who{margin:2px 0 6px;font-weight:600}
.card .first{font:400 18px/1.8 Amiri,serif;margin:6px 0}
.card .info{color:var(--mut);font-size:14.5px}
@media(prefers-reduced-motion:reduce){.mk{transition:none}}
@media(max-width:700px){
 .b summary{grid-template-columns:30px minmax(0,1fr) 26px;gap:0 10px;padding:8px;font-size:19px}
 .b .s{grid-column:2;grid-row:1}.b .a{grid-column:2;grid-row:2}
 .num{grid-column:1;grid-row:1}.mk,.nomk{grid-column:3;grid-row:2}
 .full{padding:4px 12px 12px}
}
.sec{font:700 24px/1.4 Amiri,serif;color:var(--gold);margin:26px 0 8px}
.poem .sec{padding:4px 14px 0;margin:18px 0 4px}.poem .sub{padding:0 14px 8px;margin:0;color:var(--mut);font-size:15px;border-bottom:1px solid var(--rule)}
.prose{background:var(--row);border-top:3px double var(--gold);border-bottom:3px double var(--gold);padding:14px clamp(14px,3vw,30px);font:400 20px/2.05 Amiri,serif}
.prose p{margin:0 0 10px}
.desc .b summary{grid-template-columns:38px minmax(0,1fr) 30px}
.desc .b .t{text-align:start}
.full b{color:var(--gold);font-weight:600}
.v{display:grid;grid-template-columns:38px minmax(0,1fr) minmax(0,1fr) 30px;gap:0 18px;align-items:center;padding:8px 14px;font:400 21px/1.9 Amiri,serif;border-bottom:1px solid var(--rule)}
.v:last-child{border-bottom:0}.v .s{text-align:start}.v .a{text-align:end}
.cat{display:inline-block;font-size:13px;color:var(--mut);border:1px solid var(--rule);border-radius:4px;padding:0 6px;margin-inline-start:6px;vertical-align:middle}
@media(max-width:700px){.desc .b summary{grid-template-columns:30px minmax(0,1fr) 26px}.v{grid-template-columns:30px minmax(0,1fr);gap:0 10px;padding:8px;font-size:19px}.v .s{grid-column:2;grid-row:1}.v .a{grid-column:2;grid-row:2}.v .num{grid-column:1;grid-row:1}}
@media print{.bar,.mk{display:none}.head{background:none;color:#000}.head h1{color:#000}}
"""

BORDER = '<svg class="border" aria-hidden="true" preserveAspectRatio="none"><defs><pattern id="st" width="30" height="30" patternUnits="userSpaceOnUse"><rect width="30" height="30" fill="#13294b"/><g fill="none" stroke="#d4a94a" stroke-width="1.2"><rect x="8" y="8" width="14" height="14"/><rect x="8" y="8" width="14" height="14" transform="rotate(45 15 15)"/><circle cx="15" cy="15" r="2.5" fill="#d4a94a"/><path d="M0 15H4M26 15H30"/></g></pattern></defs><rect width="100%" height="30" fill="url(#st)"/><path d="M0 0.75H10000M0 29.25H10000" stroke="#d4a94a" stroke-width="1.5"/></svg>'

JS = r"""<script>
{const TASH=/[ً-ْٰـ]/g;
const norm=s=>s.replace(TASH,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه');
const ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const rows=[...document.querySelectorAll('[data-item]')];
const idx=rows.map(r=>norm(r.textContent));
const count=document.getElementById('count');const unit=count.dataset.unit;
const setCount=n=>{count.textContent=n===rows.length?ar(rows.length)+' '+unit:ar(n)+' من '+ar(rows.length);};
setCount(rows.length);
document.getElementById('q').addEventListener('input',e=>{const t=norm(e.target.value.trim());let n=0;rows.forEach((r,i)=>{const ok=!t||idx[i].includes(t);r.hidden=!ok;if(ok)n++;});setCount(n);});
const all=o=>rows.forEach(r=>{if(!r.hidden)r.open=o;});
const oa=document.getElementById('openAll'),ca=document.getElementById('closeAll');
if(oa){oa.addEventListener('click',()=>all(true));ca.addEventListener('click',()=>all(false));}
if(location.hash){const d=document.querySelector(location.hash);if(d&&d.tagName==='DETAILS')d.open=true;}}
</script>"""

def page(title, desc, header, main):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="{esc(desc)}">
<meta name="description" content="{esc(desc)}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap">
<style>{CSS}</style>
</head>
<body>
<header class="head">
{header}
{BORDER}
</header>
<main class="wrap">
{main}
</main>
{JS}
</body>
</html>
"""

def meta_line(p):
    nx = sum(1 for v in p["verses"] if v.get("extra"))
    nh = sum(1 for v in p["verses"] if v.get("head"))
    cnt = ar(len(p["verses"]) - nx - nh) + " بيتًا" + (f" وزيادات {ar(nx)}" if nx else "")
    bits = [p.get("poet"), p.get("era"), ("بحر " + p["meter"]) if p.get("meter") else None,
            ("قافية " + p["rhyme"]) if p.get("rhyme") else None, cnt]
    return " · ".join(esc(b) for b in bits if b)

def poem_page(p, site):
    v0 = p["verses"][0]
    header = (f'<p class="crumb"><a href="index.html">← {esc(site["title"])}</a></p>\n'
              f'<h1>{esc(p["title"])}</h1>\n<p>{p.get("subtitle","")}</p>\n'
              f'<p class="meta">{meta_line(p)}</p>\n'
              f'<div class="first"><span>{v0["s"]}</span><span>{v0["a"]}</span></div>')
    rows = []
    n = 0
    for i, v in enumerate(p["verses"], 1):
        if v.get("head"):
            rows.append(f'<h2 class="sec">{esc(v["head"])}</h2>' + (f'<p class="sub">{v["sub"]}</p>' if v.get("sub") else ""))
            n = 0
            continue
        sh = v.get("sharh", "").strip()
        if v.get("note"):
            sh = f'<span class="tag z">{esc(v["note"])}</span>' + sh
        if v.get("extra"):
            label, cls = "ز", "b x"
        else:
            n += 1
            label, cls = ar(v.get("un", n)), "b"
        mk = '<span class="mk" aria-label="الشرح">▾</span>' if sh else '<span class="nomk"></span>'
        body = f'<div class="full">{sh}</div>' if sh else ''
        rows.append(f'<details class="{cls}" id="b{i}" data-item><summary><span class="num" title="{'زيادة ليست في نسختك' if v.get('extra') else ''}">{label}</span>'
                    f'<span class="s">{v["s"]}</span><span class="a">{v["a"]}</span>{mk}</summary>{body}</details>')
    intro = (f'<div class="intro"><b>{esc(p.get("intro_label","تقديم:"))}</b> {p["intro"]}</div>' if p.get("intro") else "")
    main = (f'{intro}\n<div class="bar">\n<input id="q" type="search" placeholder="ابحث في الأبيات والشروح (بلا حاجة إلى الحركات)" aria-label="بحث">\n'
            '<button id="openAll" type="button">افتح الشروح كلها</button>\n<button id="closeAll" type="button">اطوِ الشروح كلها</button>\n'
            '<span class="count" id="count" data-unit="بيتًا"></span>\n</div>\n'
            f'<div class="poem">\n' + "\n".join(rows) + '\n</div>\n'
            + (f'<p class="foot">{p["foot"]}</p>' if p.get("foot") else ""))
    return page(f'{p["title"]} · {site["title"]}', f'صفحة قصيدة «{p["title"]}» لـ{p.get("poet","")}: الأبيات متوالية بصدرها وعجزها، وفي آخر كل بيت علامة ▾ تكشف شرحه تحته. فيها بحث في الأبيات والشروح وزرّا فتح الشروح كلها وطيّها، بطابع مخطوطة مذهّبة لازوردية.', header, main)

def story_page(p, site):
    header = (f'<p class="crumb"><a href="index.html">← {esc(site["title"])}</a></p>\n'
              f'<h1>{esc(p["title"])}</h1>\n<p>{p.get("subtitle","")}</p>\n'
              f'<div class="first"><span>{esc(p.get("first",""))}</span></div>')
    out = []
    for sec in p["sections"]:
        if sec.get("title"):
            out.append(f'<h2 class="sec">{esc(sec["title"])}</h2>')
        if sec["type"] == "text":
            out.append('<div class="prose">' + "".join(f'<p>{esc(x)}</p>' for x in sec["paras"]) + '</div>')
        elif sec["type"] == "desc":
            rows = []
            if sec.get("lead"):
                rows.append(f'<div class="prose" style="border:0;padding-bottom:0"><p>{esc(sec["lead"])}</p></div>')
            for i, it in enumerate(sec["items"], 1):
                rows.append(f'<details class="b" id="d{i}" data-item><summary><span class="num">{ar(i)}</span>'
                            f'<span class="t">{esc(it["t"])}</span><span class="mk" aria-label="الشرح">▾</span></summary>'
                            f'<div class="full">{it["sharh"]}</div></details>')
            out.append('<div class="poem desc">' + "\n".join(rows) + '</div>')
        elif sec["type"] == "verses":
            rows = []
            for i, v in enumerate(sec["verses"], 1):
                if v.get("sharh"):
                    rows.append(f'<details class="b" data-item><summary><span class="num">{ar(i)}</span><span class="s">{esc(v["s"])}</span>'
                                f'<span class="a">{esc(v["a"])}</span><span class="mk" aria-label="الشرح">▾</span></summary><div class="full">{v["sharh"]}</div></details>')
                else:
                    rows.append(f'<div class="v"><span class="num">{ar(i)}</span><span class="s">{esc(v["s"])}</span><span class="a">{esc(v["a"])}</span><span></span></div>')
            out.append('<div class="poem">' + "\n".join(rows) + '</div>')
    main = ('<div class="bar">\n<input id="q" type="search" placeholder="ابحث في النص والشرح" aria-label="بحث">\n'
            '<button id="openAll" type="button">افتح الشروح كلها</button>\n<button id="closeAll" type="button">اطوِ الشروح كلها</button>\n'
            f'<span class="count" id="count" data-unit="{p.get("unit","جمل")}"></span>\n</div>\n' + "\n".join(out)
            + (f'<p class="foot">{p["foot"]}</p>' if p.get("foot") else ""))
    return page(f'{p["title"]} · {site["title"]}', f'صفحة «{p["title"]}»: القصة، ثم الوصف في جمل تحت كل منها علامة ▾ لشرح غريبها، ثم الأبيات، بطابع مخطوطة مذهّبة لازوردية.', header, main)

def index_page(poems, site):
    header = f'<h1>{esc(site["title"])}</h1>\n<p>{esc(site["tagline"])}</p>'
    cards = []
    for p in poems:
        if p.get("kind") == "story":
            cards.append(f'<a class="card" href="{p["slug"]}.html" data-item><h2>{esc(p["title"])} <span class="cat">{esc(p.get("category",""))}</span></h2>'
                         f'<div class="who">{esc(p.get("poet",""))}</div>'
                         f'<div class="first">{esc(p.get("first",""))}</div>'
                         f'<div class="info">{esc(p.get("info","قصة، ووصف في عشر جمل مشروحة، وأبيات الهاتف وجواب حسان"))}</div></a>')
            continue
        v0 = p["verses"][0]
        cards.append(f'<a class="card" href="{p["slug"]}.html" data-item><h2>{esc(p["title"])}</h2>'
                     f'<div class="who">{esc(p.get("poet",""))}</div>'
                     f'<div class="first">{v0["s"]} … {v0["a"]}</div>'
                     f'<div class="info">{meta_line({**p,"poet":None})}</div></a>')
    main = ('<div class="bar"><input id="q" type="search" placeholder="ابحث عن قصيدة أو شاعر أو قصة" aria-label="بحث">'
            '<span class="count" id="count" data-unit="صفحة"></span></div>\n'
            '<div class="cards">' + "\n".join(cards) + '</div>')
    return page(site["title"], "موقع محفوظات أدبية عربية: فهرس بطاقات للقصائد والنصوص المحفوظة مع بحث بالعنوان أو الشاعر، وكل بطاقة تفتح صفحة القصيدة بأبياتها وشرح كل بيت مطويًّا تحته. طابع مخطوطة مذهّبة بلون لازوردي وذهبي.", header, main)

def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    poems = []
    for slug in site["poems"]:
        p = json.loads((ROOT / "data" / f"{slug}.json").read_text(encoding="utf-8"))
        assert p["slug"] == slug, slug
        poems.append(p)
        fn = story_page if p.get("kind") == "story" else poem_page
        (OUT / f"{slug}.html").write_text(fn(p, site), encoding="utf-8")
    (OUT / "index.html").write_text(index_page(poems, site), encoding="utf-8")
    print("built", len(poems), "poems ->", OUT)

if __name__ == "__main__":
    main()
