#!/usr/bin/env python3
"""يبني موقع «محفوظاتي الأدبية» من site.json وملفات data/*.json إلى مجلد docs/.
كل صفحة مستقلة بذاتها (CSS وJS داخلها)، فتعمل دون إنترنت ودون خادم.
الاستعمال:  python3 build.py
"""
import json, html, pathlib, hashlib, re
ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "docs"
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ar = lambda n: str(n).translate(AR)
esc = html.escape

FONT_CSS = r"""@font-face{font-family:'Amiri';font-style:normal;font-weight:400;font-display:swap;src:url(fonts/amiri-400-arabic.woff2) format('woff2');unicode-range:U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC7, U+10EC9-10EEE, U+10EF0-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1}
@font-face{font-family:'Amiri';font-style:normal;font-weight:400;font-display:swap;src:url(fonts/amiri-400-latin.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
@font-face{font-family:'Amiri';font-style:normal;font-weight:700;font-display:swap;src:url(fonts/amiri-700-arabic.woff2) format('woff2');unicode-range:U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC7, U+10EC9-10EEE, U+10EF0-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1}
@font-face{font-family:'Amiri';font-style:normal;font-weight:700;font-display:swap;src:url(fonts/amiri-700-latin.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
@font-face{font-family:'Noto Naskh Arabic';font-style:normal;font-weight:400;font-display:swap;src:url(fonts/noto-arabic.woff2) format('woff2');unicode-range:U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC7, U+10EC9-10EEE, U+10EF0-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1}
@font-face{font-family:'Noto Naskh Arabic';font-style:normal;font-weight:400;font-display:swap;src:url(fonts/noto-latin.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
@font-face{font-family:'Noto Naskh Arabic';font-style:normal;font-weight:600;font-display:swap;src:url(fonts/noto-arabic.woff2) format('woff2');unicode-range:U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC7, U+10EC9-10EEE, U+10EF0-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1}
@font-face{font-family:'Noto Naskh Arabic';font-style:normal;font-weight:600;font-display:swap;src:url(fonts/noto-latin.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
"""

CSS = FONT_CSS + r""".poem .red,.first .red,.poem .num.rednum{color:#b3261e}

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
.head .first>span{display:inline-block;margin-inline-end:2.2em}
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
.full h4{font:700 15px/1.6 inherit;color:var(--gold);margin:4px 0 6px}
.full details.sub{border-top:1px dashed color-mix(in srgb,var(--gold) 45%,transparent);margin:10px 0 0;padding:6px 0 0}
.full details.sub>summary{display:block;list-style:none;padding:4px 2px;background:none;grid-template-columns:none;cursor:pointer;color:var(--gold);font-weight:700;font-size:15px}
.full details.sub[open]>summary{margin-bottom:6px}
.full details.sub p.note{font-size:13.5px;opacity:.75;border-right:2px solid var(--gold);padding-right:8px}
.full p.sh{text-align:center;font-family:Amiri,serif;font-size:17.5px;margin:4px 0 8px}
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
const q=document.getElementById('q');
function filter(){const t=norm(q.value.trim());let n=0,all=0;rows.forEach((r,i)=>{const ok=!t||idx[i].includes(t),live=!r.classList.contains('gone');r.hidden=!ok;if(live){all++;if(ok)n++;}});
 count.textContent=n===all?ar(all)+' '+unit:ar(n)+' من '+ar(all);}
filter();q.addEventListener('input',filter);document.addEventListener('verseschange',filter);
const all=o=>rows.forEach(r=>{if(!r.hidden)r.open=o;});
const oa=document.getElementById('openAll'),ca=document.getElementById('closeAll');
if(oa){oa.addEventListener('click',()=>all(true));ca.addEventListener('click',()=>all(false));}
if(location.hash){const d=document.querySelector(location.hash);if(d&&d.tagName==='DETAILS')d.open=true;}}
</script>"""

RECITE_CSS = r"""
#recite{border-color:var(--gold);color:var(--gold);font-weight:700}
.rpanel{background:var(--row);border:1px solid var(--gold);border-radius:6px;padding:12px 14px;margin:0 0 12px;font-size:15.5px;line-height:1.8}
.rpanel .rbtns{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
.rpanel button{font:600 14.5px "Noto Naskh Arabic",serif;padding:6px 12px;border-radius:4px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);cursor:pointer}
.rpanel button.pri{background:var(--lap);color:#f3e7c4;border-color:var(--lap)}
.rpanel button:disabled{opacity:.45;cursor:default}
.rstat{color:var(--mut)}.rstat b{color:var(--gold)}
.rheard{font:400 17px/1.8 Amiri,serif;color:var(--mut);min-height:1.8em;border-top:1px dashed var(--rule);margin-top:6px;padding-top:4px}
.rmsg{color:#b45309;font-weight:600}
.rsum{border-top:1px solid var(--rule);margin-top:8px;padding-top:6px}
.rsum ul{margin:4px 0;padding-inline-start:20px}
body.reciting .mk,body.reciting .head .first{visibility:hidden}
body.reciting .b .full{display:none}
body.reciting .b summary{cursor:pointer}
.w{border-radius:3px;transition:color .25s,background .25s}
body.reciting .w{color:transparent;background:color-mix(in srgb,var(--gold) 16%,transparent)}
body.reciting .w.ok{color:inherit;background:color-mix(in srgb,#16a34a 16%,transparent)}
body.reciting .w.ok.old{background:none}
body.reciting .w.miss{color:#b91c1c;background:none;text-decoration:underline wavy #b91c1c}
body.reciting .w.hint{color:var(--ink);opacity:.6;background:none!important;text-decoration:underline dotted}
body.reciting .b.cur summary{box-shadow:inset 0 0 0 2px var(--gold)}
@media (prefers-reduced-motion:reduce){.w{transition:none}}
"""

RECITE_JS = r"""<script>
{const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
const btn=document.getElementById('recite'),panel=document.getElementById('rpanel');
const $=s=>panel.querySelector(s);
const ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const N=s=>s.replace(/[ً-ٰٟـ]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[^ء-ي]/g,'');
const verses=[...document.querySelectorAll('.poem details.b')];
let W=[],built=false;
function build(){if(built)return;built=true;
 verses.forEach((d,vi)=>{if(d.classList.contains('gone'))return;const lab=d.querySelector('.num').textContent.trim();d.dataset.v=vi;
  d.querySelectorAll('summary .s, summary .a').forEach(el=>{el.dataset.orig=el.innerHTML;
   const parts=el.textContent.split(/(\s+)/);el.textContent='';
   parts.forEach(t=>{if(!t.trim()){el.append(t);return;}const n=N(t);if(!n){el.append(t);return;}
    const sp=document.createElement('span');sp.className='w';sp.textContent=t;sp.dataset.i=W.length;el.append(sp);
    W.push({n,t,el:sp,v:vi,lab});});});});}
// بعد حذف بيت أو استرجاعه يُعاد بناء الكلمات عند التسميع التالي، فلا يُطلب بيت محذوف
document.addEventListener('verseschange',()=>{if(!built)return;if(document.body.classList.contains('reciting'))exit();
 verses.forEach(d=>d.querySelectorAll('[data-orig]').forEach(el=>{el.innerHTML=el.dataset.orig;delete el.dataset.orig;}));
 W=[];built=false;base={p:0,m:new Map(),x:[]};cur=clone(base);hints.clear();heard='';$('.rsum').hidden=true;});
function lev(a,b){const m=a.length,n=b.length;if(!m)return n;if(!n)return m;let p=[...Array(n+1).keys()];
 for(let i=1;i<=m;i++){const c=[i];for(let j=1;j<=n;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c;}return p[n];}
const strip=x=>x.replace(/^(و|ف)(?=..)/,'').replace(/^ال(?=..)/,'');
function sim(r,e){if(r===e)return true;if(strip(r)===strip(e))return true;
 const L=Math.max(r.length,e.length);if(L<3)return false;const d=lev(r,e);return d<=(L>=7?2:1)||lev(strip(r),strip(e))<=(L>=6?1:0);}
function tokens(t){const a=t.split(/\s+/).map(N).filter(Boolean),o=[];
 for(let i=0;i<a.length;i++){if(a[i].length===1&&'وفبلك'.includes(a[i])&&a[i+1]){o.push(a[i]+a[i+1]);i++;}else o.push(a[i]);}return o;}
const clone=s=>({p:s.p,m:new Map(s.m),x:s.x.slice()});
function align(s,toks){for(const r of toks){if(s.p>=W.length){s.x.push(r);continue;}let hit=-1;
  if(W[s.p+1]&&sim(r,W[s.p].n+W[s.p+1].n)){s.m.set(s.p,'ok');s.m.set(s.p+1,'ok');s.p+=2;continue;}
  for(let k=0;k<=4&&s.p+k<W.length;k++){const e=W[s.p+k].n;if(sim(r,e)&&(k===0||r.length>=3||(k<=2&&r===e))){hit=k;break;}}
  if(hit<0){if(s.p>0&&sim(r,W[s.p-1].n))continue;s.x.push(r);continue;}
  for(let k=0;k<hit;k++)if(!s.m.has(s.p+k))s.m.set(s.p+k,'miss');
  s.m.set(s.p+hit,'ok');s.p+=hit+1;}
 return s;}
let base={p:0,m:new Map(),x:[]},cur=clone(base),rec=null,active=false,hints=new Set(),heard='';
function render(){W.forEach((w,i)=>{const m=cur.m.get(i);w.el.className='w'+(m?' '+m:'')+(m==='ok'&&i<cur.p-3?' old':'')+(!m&&hints.has(w.v)?' hint':'');});
 verses.forEach(d=>d.classList.remove('cur'));const c=W[Math.min(cur.p,W.length-1)];if(c){const d=verses[c.v];d.classList.add('cur');
  const r=d.getBoundingClientRect();if(r.top<80||r.bottom>innerHeight-60)d.scrollIntoView({block:'center',behavior:'smooth'});}
 let ok=0,miss=0;cur.m.forEach(v=>v==='ok'?ok++:miss++);
 $('.rstat').innerHTML='صحيح: <b>'+ar(ok)+'</b> · فائت: <b>'+ar(miss)+'</b> · من '+ar(W.length)+' كلمة'+(c?' · البيت الحالي: <b>'+c.lab+'</b>':'')+(active?' · <b>يستمع…</b>':'');
 $('.rheard').textContent=heard?('سمعتُ: '+heard):'';}
function msg(t){$('.rmsg').textContent=t||'';}
function startRec(){if(!SR){msg('متصفحك لا يدعم التعرّف على الكلام. استعمل Chrome أو Edge أو Safari، مع اتصال بالإنترنت.');return;}
 if(!rec){rec=new SR();rec.lang='ar-SA';rec.continuous=true;rec.interimResults=true;rec.maxAlternatives=1;
  rec.onresult=e=>{let t='';for(let i=0;i<e.results.length;i++)t+=e.results[i][0].transcript+' ';heard=t.trim().split(/\s+/).slice(-12).join(' ');cur=align(clone(base),tokens(t));render();};
  rec.onerror=e=>{if(e.error==='not-allowed'||e.error==='service-not-allowed'){active=false;
    msg('لم يُسمح باستعمال الميكروفون. اسمح به من إعدادات المتصفح، وإن كنت تفتح الصفحة داخل Claude فافتحها من رابط GitHub Pages: '+panel.dataset.pages);}
   else if(e.error==='network'){msg('التعرّف على الكلام يحتاج إلى اتصال بالإنترنت.');}
   else if(e.error==='audio-capture'){active=false;msg('لم يُعثر على ميكروفون.');}
   else if(e.error==='language-not-supported'){active=false;msg('المتصفح لا يدعم التعرّف على العربية.');}};
  rec.onend=()=>{base=clone(cur);if(active){try{rec.start();}catch(_){}}else{setBtns();render();}};}
 active=true;msg('');setBtns();try{rec.start();}catch(_){}render();}
function stopRec(){active=false;if(rec)try{rec.stop();}catch(_){}setBtns();render();}
function setBtns(){$('.rstart').textContent=active?'⏸ إيقاف مؤقت':'🎙 ابدأ الكلام';}
function summary(){stopRec();const missBy={};cur.m.forEach((v,i)=>{if(v==='miss'){const w=W[i];(missBy[w.lab]=missBy[w.lab]||[]).push(w.t);}});
 let ok=0;cur.m.forEach(v=>{if(v==='ok')ok++;});const last=W[Math.max(0,cur.p-1)];
 let h='<b>ملخص التسميع</b><br>صحيح '+ar(ok)+' من '+ar(cur.p)+' كلمة سمّعتَها'+(last?'، وتوقّفتَ عند البيت '+last.lab:'')+'.';
 const ks=Object.keys(missBy);h+=ks.length?'<br>الكلمات الفائتة أو المخالفة:<ul>'+ks.map(k=>'<li>البيت '+k+': '+missBy[k].join('، ')+'</li>').join('')+'</ul>':'<br>لا كلمات فائتة.';
 const hv=[...hints].map(v=>verses[v].querySelector('.num').textContent.trim());if(hv.length)h+='الأبيات التي كشفتَها: '+hv.join('، ')+'.<br>';
 if(cur.x.length)h+='كلمات سمعتُها ولم أطابقها بشيء ('+ar(cur.x.length)+'): '+cur.x.slice(0,25).join(' ')+(cur.x.length>25?' …':'')+'<br><span class="rstat">قد يكون بعضها خطأً في التعرّف الآلي لا في حفظك.</span>';
 $('.rsum').innerHTML=h;$('.rsum').hidden=false;}
function enter(){build();document.body.classList.add('reciting');verses.forEach(d=>d.open=false);panel.hidden=false;btn.textContent='✕ أنهِ وضع التسميع';
 if(!SR)msg('متصفحك لا يدعم التعرّف على الكلام. استعمل Chrome أو Edge أو Safari، مع اتصال بالإنترنت.');render();panel.scrollIntoView({block:'nearest'});}
function exit(){stopRec();document.body.classList.remove('reciting');panel.hidden=true;btn.textContent='🎙 تسميع';verses.forEach(d=>d.classList.remove('cur'));}
btn.addEventListener('click',()=>document.body.classList.contains('reciting')?exit():enter());
$('.rstart').addEventListener('click',()=>active?stopRec():startRec());
$('.rhint').addEventListener('click',()=>{const c=W[Math.min(cur.p,W.length-1)];if(c){hints.add(c.v);render();}});
$('.rskip').addEventListener('click',()=>{if(cur.p<W.length){cur.m.set(cur.p,'miss');cur.p++;base=clone(cur);if(active&&rec)rec.abort();render();}});
$('.rend').addEventListener('click',summary);
$('.rreset').addEventListener('click',()=>{base={p:0,m:new Map(),x:[]};cur=clone(base);hints.clear();heard='';$('.rsum').hidden=true;if(active&&rec)rec.abort();render();});
verses.forEach((d,vi)=>d.querySelector('summary').addEventListener('click',e=>{if(!document.body.classList.contains('reciting'))return;e.preventDefault();
 const i=W.findIndex(w=>w.v===vi);if(i<0)return;for(const k of [...cur.m.keys()])if(k>=i)cur.m.delete(k);cur.p=i;base=clone(cur);if(active&&rec)rec.abort();render();}));}
</script>"""

RECITE_PANEL = ('<div class="rpanel" id="rpanel" hidden data-pages="{pages}">'
 '<div>اضغط «ابدأ الكلام» وسمّع من حفظك: تظهر كل كلمة تنطقها صحيحة في موضعها، وتظهر الكلمة التي تتجاوزها بالأحمر. للبدء من بيت آخر اضغط على البيت. '
 'يعمل في Chrome وEdge وSafari، ويحتاج إلى اتصال بالإنترنت وإذن الميكروفون.</div>'
 '<div class="rbtns"><button type="button" class="rstart pri">🎙 ابدأ الكلام</button><button type="button" class="rhint">اكشف البيت الحالي</button>'
 '<button type="button" class="rskip">تجاوز كلمة</button><button type="button" class="rend">أنهِ وأظهر الملخص</button><button type="button" class="rreset">ابدأ من الأول</button></div>'
 '<div class="rstat"></div><div class="rmsg" role="status"></div><div class="rheard"></div><div class="rsum" hidden></div></div>')

APP_NAME = "بيت القصيدة"
APP_HEAD = f"""<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#13294b">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{APP_NAME}">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png?v=5">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png?v=5">"""

# التطبيق: تسجيل عامل الخدمة (يعمل دون إنترنت بعد أول فتح)، وتمييز وضع التطبيق المثبَّت.
APP_JS = r"""<script>
{const sa=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
if(sa){document.documentElement.classList.add('app');document.title=document.title.replace('محفوظاتي الأدبية','بيت القصيدة');
 addEventListener('DOMContentLoaded',()=>{const h=document.querySelector('.head h1');if(h&&h.textContent==='محفوظاتي الأدبية')h.textContent='بيت القصيدة';
 document.querySelectorAll('.crumb a').forEach(a=>{a.textContent=a.textContent.replace('محفوظاتي الأدبية','بيت القصيدة');});});}
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost')){addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{});});}}
</script>"""

APP_CSS = r"""
.head{padding-top:max(clamp(22px,4vw,48px),calc(env(safe-area-inset-top) + 14px));padding-inline:max(5vw,16px,env(safe-area-inset-left))}
body{padding-bottom:env(safe-area-inset-bottom)}
html.app{-webkit-tap-highlight-color:transparent}
html.app body{overscroll-behavior-y:none}
"""

def page(title, desc, header, main, extra_js="", extra_css="", js=JS):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="claude:search" content="{esc(desc)}">
<meta name="description" content="{esc(desc)}">
{APP_HEAD}
<style>{CSS}{APP_CSS}{extra_css}</style>
</head>
<body>
<header class="head">
{header}
{BORDER}
</header>
<main class="wrap">
{main}
</main>
{js}
{APP_JS}
{extra_js}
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

# الاستماع: تسجيل صوتي لكل قصيدة (اختياري) في data/<slug>.json:
#   "audio": {"src": "audio/<slug>.m4a", "by": "اسم المنشد", "times": {"<رقم عنصر البيت في verses، من ١>": [بداية, نهاية], ...}}
# يُحمَّل الملف عند أول تشغيل فقط، ويخزنه عامل الخدمة فيعمل بعدها دون إنترنت.
AUDIO_CSS = r"""
#listen{border-color:var(--gold);color:var(--gold);font-weight:700}
.apanel{background:var(--row);border:1px solid var(--gold);border-radius:6px;padding:12px 14px;margin:0 0 12px;font-size:15.5px;line-height:1.8}
.apanel .arow{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;margin:6px 0}
.apanel label{display:inline-flex;align-items:center;gap:6px;color:var(--mut)}
.apanel select{font:600 15px "Noto Naskh Arabic",serif;padding:3px 6px;border:1px solid var(--rule);border-radius:4px;background:var(--bg);color:var(--ink);max-width:12em}
.apanel button{font:600 15px "Noto Naskh Arabic",serif;padding:6px 14px;border-radius:4px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);cursor:pointer}
.apanel button.pri{background:var(--lap);color:#f3e7c4;border-color:var(--lap);min-width:7em}
.apanel button:disabled{opacity:.45;cursor:default}
.astat{color:var(--mut)}.astat b{color:var(--gold)}
.aprog{height:4px;background:var(--rule);border-radius:2px;overflow:hidden;margin-top:6px}.aprog i{display:block;height:100%;width:0;background:var(--gold)}
body.listening .b.timed .num{cursor:pointer}
body.listening .b:not(.timed){opacity:.55}
.b.inrange summary{background:color-mix(in srgb,var(--gold) 6%,transparent)}
.b.playing summary{box-shadow:inset 0 0 0 2px var(--gold);background:color-mix(in srgb,var(--gold) 14%,transparent)}
"""

AUDIO_PANEL = ('<div class="apanel" id="apanel" hidden data-src="{src}">'
 '<div class="astat">{by}اختر من أي بيت تبدأ وإلى أي بيت تنتهي، وكم مرة يتكرر. ويمكنك أيضًا الضغط على رقم البيت ليبدأ منه.</div>'
 '<div class="arow"><label>من البيت <select class="afrom"></select></label><label>إلى البيت <select class="ato"></select></label></div>'
 '<div class="arow"><label>تكرار كل بيت <select class="arepv"><option value="1">مرة</option><option value="2">مرتين</option><option value="3">٣ مرات</option><option value="5">٥ مرات</option><option value="10">١٠ مرات</option></select></label>'
 '<label>تكرار المقطع كله <select class="arepr"><option value="1">مرة</option><option value="2">مرتين</option><option value="3">٣ مرات</option><option value="5">٥ مرات</option><option value="0">بلا توقف</option></select></label>'
 '<label>السرعة <select class="arate"><option value="0.75">بطيئة</option><option value="1" selected>عادية</option><option value="1.25">أسرع</option></select></label></div>'
 '<div class="arow"><button type="button" class="aplay pri">▶ تشغيل</button><button type="button" class="aprev">البيت السابق</button><button type="button" class="anext">البيت التالي</button>'
 '<label><input type="checkbox" class="afollow" checked> تتبُّع البيت</label></div>'
 '<div class="astat amsg" role="status"></div><div class="aprog"><i></i></div></div>')

AUDIO_JS = r"""<script>
{const P=document.getElementById('apanel'),B=document.getElementById('listen');
if(P&&B){const T=JSON.parse(document.getElementById('atimes').textContent),ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const $=c=>P.querySelector(c),fromS=$('.afrom'),toS=$('.ato'),repV=$('.arepv'),repR=$('.arepr'),rate=$('.arate'),play=$('.aplay'),msg=$('.amsg'),bar=$('.aprog i'),follow=$('.afollow');
const ALL=Object.keys(T).map(Number).sort((a,b)=>a-b).map(i=>{const d=document.getElementById('b'+i);d.classList.add('timed');return{i,d,t:T[i],lab:d.querySelector('.num').textContent.trim(),s:d.querySelector('.s').textContent.trim()};});
let V=[];
function fill(){V=ALL.filter(v=>!v.d.classList.contains('gone'));fromS.textContent=toS.textContent='';
 V.forEach((v,k)=>{const o=()=>{const e=document.createElement('option');e.value=k;e.textContent=v.lab+' · '+v.s.split(/\s+/).slice(0,3).join(' ');return e;};fromS.append(o());toS.append(o());});
 toS.value=V.length-1;}
fill();
const au=new Audio();au.preload='auto';let loaded=null,cur=-1,rv=0,rr=0,timer=0,url='';
function sel(){let a=+fromS.value,b=+toS.value;if(b<a){[a,b]=[b,a];}return[a,b];}
function mark(){const[a,b]=sel();V.forEach((v,k)=>v.d.classList.toggle('inrange',k>=a&&k<=b));}
function stat(){const[a,b]=sel();if(cur<0){msg.textContent='';return;}
 const nv=+repV.value,nr=+repR.value;msg.innerHTML='البيت <b>'+V[cur].lab+'</b>'+(nv>1?' · التكرار '+ar(rv+1)+' من '+ar(nv):'')+(nr!==1?' · دورة المقطع '+ar(rr+1)+(nr?' من '+ar(nr):''):'');}
function hl(){V.forEach((v,k)=>v.d.classList.toggle('playing',k===cur));if(cur>=0&&follow.checked){const r=V[cur].d.getBoundingClientRect();if(r.top<80||r.bottom>innerHeight-40)V[cur].d.scrollIntoView({block:'center',behavior:'smooth'});}stat();}
async function load(){if(loaded)return loaded;msg.textContent='جارٍ تحميل التسجيل…';play.disabled=true;
 loaded=fetch(P.dataset.src).then(r=>{if(!r.ok)throw new Error(r.status);return r.blob();}).then(b=>{url=URL.createObjectURL(b);au.src=url;return new Promise((ok,no)=>{au.onloadedmetadata=ok;au.onerror=()=>no(new Error('decode'));});})
  .catch(e=>{loaded=null;throw e;}).finally(()=>{play.disabled=false;});return loaded;}
function seek(k){cur=k;au.currentTime=V[k].t[0];hl();}
function step(){if(cur<0||au.paused)return;const t=au.currentTime,v=V[cur],[a,b]=sel(),dur=au.duration||1;bar.style.width=(t/dur*100)+'%';
 if(t<v.t[1]-0.02)return;
 if(rv+1<+repV.value){rv++;seek(cur);return;}
 rv=0;if(cur<b){const nx=cur+1;if(Math.abs(V[nx].t[0]-v.t[1])>0.15)au.currentTime=V[nx].t[0];cur=nx;hl();return;}
 const nr=+repR.value;if(nr===0||rr+1<nr){rr++;seek(a);return;}
 stop(true);}
function tick(){step();if(!au.paused)timer=requestAnimationFrame(tick);}
async function start(k){if(!V.length)return;try{await load();}catch(e){msg.textContent='تعذّر تحميل التسجيل. تأكد من الاتصال بالإنترنت عند أول تشغيل.';return;}
 au.playbackRate=+rate.value;if(k!=null){rv=0;rr=0;seek(k);}else if(cur<0){rv=0;rr=0;seek(sel()[0]);}
 try{await au.play();}catch(e){msg.textContent='اضغط «تشغيل» مرة أخرى.';return;}play.textContent='⏸ إيقاف مؤقت';cancelAnimationFrame(timer);timer=requestAnimationFrame(tick);}
function pause(){au.pause();play.textContent='▶ متابعة';}
function stop(done){au.pause();play.textContent='▶ تشغيل';if(done){msg.textContent='انتهى المقطع.';cur=-1;rv=rr=0;V.forEach(v=>v.d.classList.remove('playing'));}}
au.addEventListener('timeupdate',step);
au.addEventListener('ended',()=>stop(true));
play.onclick=()=>au.paused?start():pause();
$('.anext').onclick=()=>{const[a,b]=sel();const k=Math.min((cur<0?a-1:cur)+1,b);rv=0;start(k);};
$('.aprev').onclick=()=>{const[a]=sel();const k=Math.max((cur<0?a+1:cur)-1,a);rv=0;start(k);};
rate.onchange=()=>{au.playbackRate=+rate.value;};
[fromS,toS].forEach(s=>s.onchange=()=>{mark();const[a,b]=sel();if(cur>=0&&(cur<a||cur>b)){rv=0;rr=0;if(!au.paused)seek(a);else cur=-1;}stat();});
[repV,repR].forEach(s=>s.onchange=stat);
ALL.forEach(v=>v.d.querySelector('.num').addEventListener('click',e=>{const k=V.indexOf(v);if(P.hidden||k<0)return;e.preventDefault();e.stopPropagation();
 if(+toS.value<k)toS.value=V.length-1;fromS.value=k;mark();rv=0;rr=0;start(k);}));
B.onclick=()=>{P.hidden=!P.hidden;document.body.classList.toggle('listening',!P.hidden);B.classList.toggle('on',!P.hidden);
 if(P.hidden){stop();V.forEach(v=>v.d.classList.remove('inrange','playing'));}else{mark();const rp=document.getElementById('rpanel'),rb=document.getElementById('recite');if(rp&&!rp.hidden&&rb)rb.click();}};
document.addEventListener('verseschange',()=>{stop();cur=-1;rv=rr=0;ALL.forEach(v=>v.d.classList.remove('inrange','playing'));fill();if(!P.hidden)mark();});
if('mediaSession' in navigator){navigator.mediaSession.setActionHandler('play',()=>start());navigator.mediaSession.setActionHandler('pause',pause);
 navigator.mediaSession.setActionHandler('nexttrack',()=>$('.anext').click());navigator.mediaSession.setActionHandler('previoustrack',()=>$('.aprev').click());}
}}
</script>"""

def audio_bits(p):
    a = p.get("audio")
    if not a or not a.get("times"):
        return "", "", ""
    by = f'التسجيل بصوت {esc(a["by"])}. ' if a.get("by") else ""
    panel = AUDIO_PANEL.format(src=esc(a["src"]), by=by)
    data = '<script type="application/json" id="atimes">' + json.dumps(a["times"]) + '</script>'
    return '<button id="listen" type="button">🎧 استماع</button>\n', panel + "\n", data + AUDIO_JS

# عدّاد أخطاء التسميع: رقم البيت نفسه هو الزر، والعدد شارة مطلقة الموضع فوق الدائرة، فلا يتغير عرض البيت ولا خطه.
# المخزن (localStorage، المفتاح mahfuzati-errors): {slug: {مفتاح البيت: {n العدد, s, a, l رقم البيت, w بيت/جملة, i معرّف العنصر, o ترتيبه, m الكلمات المعلَّمة}}}
# m اختياري: {s3: حروف الكلمة} أي الكلمة الرابعة من الصدر (s) أو العجز (a). تُحذف العلامة إذا تغيّرت الكلمة في data/.
# مفتاح البيت من حروف صدره (بلا حركات) لا من ترتيبه، فلا تنزاح الأعداد إذا أُدرج بيت جديد.
def verse_keys():
    seen = {}
    def key(text):
        t = html.unescape(re.sub(r"<[^>]+>", "", text))
        t = "".join(c for c in t if "\u0621" <= c <= "\u064a" and c != "\u0640")
        k = hashlib.sha1(re.sub("[أإآ]", "ا", t).encode()).hexdigest()[:8]
        seen[k] = seen.get(k, 0) + 1
        return k if seen[k] == 1 else f"{k}-{seen[k]}"
    return key

ERR_CSS = r"""
:root{--err:light-dark(#b3261e,#c9372c)}
[data-k] .num{position:relative;cursor:pointer;user-select:none;-webkit-user-select:none;touch-action:manipulation}
[data-k] .num::after{content:"";position:absolute;inset:-9px}
.has-err .num::after{inset-inline-end:0} /* لا يحجب الكلمة الأولى */
[data-k] .num:active{background:color-mix(in srgb,var(--err) 22%,transparent)}
[data-k] .num:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.num[data-e]::before{content:attr(data-e);box-sizing:border-box;position:absolute;top:-9px;inset-inline-start:-9px;min-width:18px;height:18px;padding:0 4px;border-radius:9px;background:var(--err);color:#fff;font:700 13px/18px Amiri,serif;text-align:center}
.ebar{margin:0 0 6px;color:var(--mut);font-size:15px}
.ew{border-radius:4px;transition:background .2s}
.has-err .ew{cursor:pointer;touch-action:manipulation}
body:not(.reciting) .ew.bad{color:light-dark(#b3261e,#ff9d92);background:color-mix(in srgb,var(--err) 16%,transparent)}
.toast{position:fixed;inset-inline:12px;bottom:calc(14px + env(safe-area-inset-bottom));z-index:30;display:flex;align-items:center;gap:12px;width:fit-content;max-width:calc(100% - 24px);margin:0 auto;background:var(--lap);color:#f4ead2;border:1px solid var(--gold);border-radius:10px;padding:8px 16px;font-size:15.5px;box-shadow:0 6px 24px #0005}
.toast button{font:700 15px "Noto Naskh Arabic",serif;background:none;border:0;color:#f1d58e;text-decoration:underline;cursor:pointer;min-height:36px;padding:0 6px}
@media print{.ebar,.epanel,.toast,.num[data-e]::before{display:none}}
"""

ERR_LIST_CSS = r"""
.ebox{border-top:3px double var(--gold);border-bottom:3px double var(--gold);background:var(--row);padding:4px 0}
.ez{font:600 14px "Noto Naskh Arabic",serif;min-height:36px;padding:0 12px;border:1px solid var(--rule);border-radius:4px;background:none;color:var(--mut);cursor:pointer}
.epanel,.epoem{border:1px solid var(--rule);border-radius:6px;background:var(--row);margin:0 0 12px}
:is(.epanel,.epoem)>summary{list-style:none;display:flex;align-items:center;gap:4px 12px;min-height:46px;padding:6px 14px;cursor:pointer;font-weight:600}
:is(.epanel,.epoem)>summary::-webkit-details-marker{display:none}
:is(.epanel,.epoem)>summary:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
:is(.epanel,.epoem)>summary .mk{margin-inline-start:auto;flex:none;font-style:normal}
:is(.epanel,.epoem)[open]>summary .mk{transform:rotate(180deg)}
.epanel>summary b{color:var(--mut);font-weight:400}
.epanel>summary b.has{min-width:26px;height:24px;padding:0 7px;border-radius:12px;background:var(--err);color:#fff;font:700 16px/24px Amiri,serif;text-align:center}
:is(.epanel,.epoem) .ebox{border-bottom:1px solid var(--rule)}
.epanel .empty{padding:0 14px 10px;margin:0;text-align:start}
.eend{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;padding:10px 14px}
.eend a{color:var(--gold);font-weight:600}
body:is(.reciting,.trimming) .epanel{display:none}
:is(.b,.v).found{box-shadow:inset 0 0 0 2px var(--gold)}
.e{display:grid;grid-template-columns:minmax(0,1fr) 30px;gap:0 18px;align-items:center;padding:8px 14px;border-bottom:1px solid var(--rule)}
.e:last-child{border-bottom:0}
.e a{display:grid;grid-template-columns:38px minmax(0,1fr) minmax(0,1fr);gap:0 18px;align-items:center;text-decoration:none;font:400 21px/1.9 Amiri,serif}
.e a.t{grid-template-columns:38px minmax(0,1fr)}
.e .a{text-align:end}
.ec{display:flex;flex-direction:column;align-items:center;gap:6px}
.ec b{min-width:26px;height:24px;padding:0 6px;border-radius:12px;background:var(--err);color:#fff;font:700 16px/24px Amiri,serif;text-align:center}
.ec button{position:relative;width:28px;height:24px;border:1px solid var(--rule);border-radius:4px;background:none;color:var(--ink);font:700 17px/1 Amiri,serif;padding:0;cursor:pointer}
.ec button::after{content:"";position:absolute;inset:-4px -10px -10px}
.empty{color:var(--mut);padding:30px 0;text-align:center}
@media(max-width:700px){.e{gap:0 10px;padding:8px;grid-template-columns:minmax(0,1fr) 26px}.e a,.e a.t{grid-template-columns:30px minmax(0,1fr);gap:0 10px;font-size:19px}
 .e .s{grid-column:2;grid-row:1}.e .a{grid-column:2;grid-row:2}.e .num{grid-column:1;grid-row:1}}
"""

# مشترك بين صفحات النصوص وصفحة الأخطاء والصفحة الرئيسة
ERR_LIB = r"""<script>
const ERR=(()=>{const K='mahfuzati-errors',ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
let mem={};
const load=()=>{try{const v=JSON.parse(localStorage.getItem(K)||'{}');return v&&typeof v==='object'?v:{};}catch(_){return mem;}};
const save=d=>{mem=d;let ok=true;try{localStorage.setItem(K,JSON.stringify(d));}catch(_){ok=false;}document.dispatchEvent(new Event('errorschange'));return ok;};
// الأبيات المحذوفة من العرض: {slug: {مفتاح البيت: 1}}. view = الأخطاء بلا أبيات محذوفة، وأعدادها باقية في المخزن حتى تُسترجع
const KD='mahfuzati-hidden';let memD={};
const gone=()=>{try{const v=JSON.parse(localStorage.getItem(KD)||'{}');return v&&typeof v==='object'?v:{};}catch(_){return memD;}};
const saveGone=d=>{memD=d;try{localStorage.setItem(KD,JSON.stringify(d));return true;}catch(_){return false;}};
const view=()=>{const d=load(),g=gone();Object.keys(g).forEach(s=>{if(!d[s])return;Object.keys(g[s]).forEach(k=>{delete d[s][k];});if(!Object.keys(d[s]).length)delete d[s];});return d;};
const plural=(n,one,two,few,many,hundred)=>{const r=n%100;return n===1?one:n===2?two:ar(n)+' '+(r>=3&&r<=10?few:r>=11?many:hundred);};
const bare=t=>t.replace(/[^\u0621-\u063a\u0641-\u064a]/g,'');
const errs=n=>n?plural(n,'خطأ واحد','خطآن','أخطاء','خطأً','خطأ'):'لا أخطاء';
const sum=o=>Object.values(o||{}).reduce((t,r)=>t+r.n,0);
let box=null,timer=0;
function toast(text,undo){if(!box){box=document.createElement('div');box.className='toast';box.setAttribute('role','status');document.body.append(box);}
 box.textContent='';const t=document.createElement('span');t.textContent=text;box.append(t);
 if(undo){const b=document.createElement('button');b.type='button';b.textContent='تراجع';b.onclick=()=>{box.hidden=true;undo();};box.append(b);}
 box.hidden=false;clearTimeout(timer);timer=setTimeout(()=>{box.hidden=true;},6000);}
const watch=f=>{document.addEventListener('errorschange',f);addEventListener('pageshow',e=>{if(e.persisted)f();});addEventListener('storage',e=>{if(e.key===K||e.key===KD||e.key===null)f();});};
return{bare,ar,load,save,gone,saveGone,view,errs,sum,plural,toast,watch,all:d=>Object.values(d).reduce((t,o)=>t+sum(o),0)};})();
</script>"""

# قائمة الأبيات المخطأ فيها لقصيدة واحدة، بعددها وزر الإنقاص: مشتركة بين صفحة النص والصفحة الرئيسة وصفحة الأخطاء. توضع بعد ERR_LIB
ERR_LIST = r"""<script>
const ELIST=(()=>{const mk=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;};
const verses=(n,w)=>w==='الجملة'?ERR.plural(n,'جملة واحدة','جملتين','جمل','جملةً','جملة'):ERR.plural(n,'بيت واحد','بيتين','أبيات','بيتًا','بيت');
function change(text,f){const before=JSON.stringify(ERR.load()),d=ERR.load();f(d);ERR.save(d);ERR.toast(text,()=>{ERR.save(JSON.parse(before));});}
const info=o=>{const rs=Object.values(o),ws=new Set(rs.map(r=>r.w));return ERR.errs(ERR.sum(o))+' في '+(ws.size>1?ERR.ar(rs.length)+' من الأبيات والجمل':verses(rs.length,rs[0].w));};
function zero(s,o,name){const z=mk('button','ez','صفّر العدّاد');z.type='button';z.onclick=()=>change('صُفّر عدّاد «'+name+'»',m=>{Object.keys(o).forEach(k=>{delete m[s][k];});if(!Object.keys(m[s]).length)delete m[s];});return z;}
// نص الشطر، والكلمات المعلَّمة فيه ملوّنة
function words(cls,text,p,m){const e=mk('span',cls);if(!m)e.textContent=text;else{let i=0;text.split(/(\s+)/).forEach(t=>{if(!t.trim()){e.append(t);return;}e.append(m[p+i++]?mk('span','ew bad',t):t);});}return e;}
function rows(s,o,byN,page){const box=mk('div','ebox');
 Object.entries(o).sort((x,y)=>(byN?y[1].n-x[1].n:0)||x[1].o-y[1].o).forEach(([k,r])=>{const e=mk('div','e'),a=mk('a',r.a?'':'t');a.href=page+'#'+r.i;a.append(mk('span','num',r.l),words('s',r.s,'s',r.m));if(r.a)a.append(words('a',r.a,'a',r.m));
  const c=mk('div','ec'),n=mk('b','',ERR.ar(r.n));n.title=ERR.errs(r.n);const b=mk('button','','−');b.type='button';b.setAttribute('aria-label','أنقص خطأً من '+r.w+' '+r.l);
  b.onclick=()=>change(r.w+' '+r.l+': '+ERR.errs(r.n-1),m=>{const x=m[s]&&m[s][k];if(!x)return;if(--x.n<1)delete m[s][k];if(!Object.keys(m[s]).length)delete m[s];});
  c.append(n,b);e.append(a,c);box.append(e);});return box;}
return{mk,info,zero,rows};})();
</script>"""

ERR_JS = r"""<script>
{const bar=document.getElementById('ebar'),slug=bar.dataset.slug,panel=document.getElementById('epanel'),box=panel.querySelector('.ein'),poem=document.querySelector('.poem');
const rows=[...document.querySelectorAll('[data-k]')].map((el,o)=>{const num=el.querySelector('.num'),t=c=>{const x=el.querySelector(c);return x?x.textContent.trim():'';};
 return{el,num,k:el.dataset.k,snap:{s:t('.s')||t('.t'),a:t('.a'),l:num.textContent.trim(),w:el.dataset.w||'البيت',i:el.id,o}};});
// الكلمات: تُلفّ كلمات البيت المخطأ فيه وحده في .ew حتى يُضغط عليها. الكلمة الواحدة قد تتوزع على أكثر من عنصر (كالحروف الحمراء)، فتشترك أجزاؤها في data-w
function wrap(r){[['.s','s'],['.t','s'],['.a','a']].forEach(([c,p])=>{const el=r.el.querySelector(c);if(!el)return;
  const tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),ns=[];while(tw.nextNode())ns.push(tw.currentNode);let i=-1,gap=true;
  ns.forEach(t=>{const f=document.createDocumentFragment();t.data.split(/(\s+)/).forEach(x=>{if(!x)return;if(!x.trim()){gap=true;f.append(x);return;}
    if(gap){i++;gap=false;}const w=document.createElement('span');w.className='ew';w.dataset.w=p+i;w.textContent=x;f.append(w);});t.replaceWith(f);});});}
function mark(r,m){r.el.classList.toggle('has-err',!!m);if(m&&!r.el.querySelector('.ew'))wrap(r);r.el.querySelectorAll('.ew').forEach(w=>w.classList.toggle('bad',!!(m&&m[w.dataset.w])));}
const word=(r,w)=>[...r.el.querySelectorAll('.ew[data-w="'+w+'"]')].map(x=>x.textContent).join('');
function toggle(r,w){const d=ERR.load(),x=d[slug]&&d[slug][r.k];if(!x)return null;const m=x.m||(x.m={}),on=!m[w];if(on)m[w]=ERR.bare(word(r,w));else delete m[w];if(!Object.keys(m).length)delete x.m;ERR.save(d);return on;}
function paint(){const m=ERR.load()[slug]||{};rows.forEach(r=>{const n=(m[r.k]||{}).n||0;if(n)r.num.dataset.e=ERR.ar(n);else delete r.num.dataset.e;
  mark(r,n?(m[r.k].m||{}):null);
  r.num.setAttribute('aria-label',r.snap.w+' '+r.snap.l+'، '+ERR.errs(n)+'. اضغط لإضافة خطأ');});
 const v=ERR.view()[slug],t=ERR.sum(v),y=poem.getBoundingClientRect().top,above=panel.getBoundingClientRect().bottom<0,cnt=panel.querySelector('b');
 cnt.textContent=t?ERR.ar(t):'لا شيء';cnt.classList.toggle('has',!!t);
 if(t){const f=ELIST.mk('div','eend'),all=ELIST.mk('a','','أخطاء القصائد كلها');all.href='index.html#errors';f.append(ELIST.zero(slug,v,panel.dataset.title),all);box.replaceChildren(ELIST.rows(slug,v,true,''),f);}
 else box.replaceChildren(ELIST.mk('p','empty','لا أخطاء مسجّلة هنا بعد.'));
 // القائمة فوق الأبيات، فإن كانت مفتوحة خارج الشاشة فلا تزحزح البيت الذي بين يديك
 if(above)scrollBy({top:poem.getBoundingClientRect().top-y,behavior:'instant'});}
box.addEventListener('click',e=>{const a=e.target.closest('.e a');if(!a)return;const el=document.getElementById(a.hash.slice(1));if(!el)return;e.preventDefault();
 if(el.hidden){const q=document.getElementById('q');q.value='';q.dispatchEvent(new Event('input'));}
 el.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});el.classList.add('found');setTimeout(()=>el.classList.remove('found'),2500);});
function add(r,by){const d=ERR.load(),m=d[slug]||(d[slug]={}),n=Math.max(0,((m[r.k]||{}).n||0)+by);
 if(n)m[r.k]={...m[r.k],...r.snap,n};else delete m[r.k];if(!Object.keys(m).length)delete d[slug];
 return[n,ERR.save(d)];}
rows.forEach(r=>{r.num.setAttribute('role','button');r.num.tabIndex=0;
 const hit=e=>{if(document.body.classList.contains('listening'))return;e.preventDefault();e.stopPropagation();const[n,ok]=add(r,1);
  ERR.toast(r.snap.w+' '+r.snap.l+': '+ERR.errs(n)+(ok?(n===1?'. ولك أن تضغط الكلمة التي أخطأت فيها':''):' (لن يُحفظ: التخزين ممنوع في هذا المتصفح)'),()=>add(r,-1));};
 r.num.addEventListener('click',hit);
 r.el.addEventListener('click',e=>{const w=e.target.closest('.ew');if(!w||!r.el.classList.contains('has-err')||['reciting','listening','trimming'].some(c=>document.body.classList.contains(c)))return;
  e.preventDefault();const k=w.dataset.w,on=toggle(r,k);if(on===null)return;ERR.toast((on?'عُلِّمت':'أُزيلت العلامة عن')+' «'+word(r,k)+'» في '+r.snap.w+' '+r.snap.l,()=>toggle(r,k));});
 r.num.addEventListener('keydown',e=>{if(e.key!=='Enter'&&e.key!==' ')return;if(document.body.classList.contains('listening')){e.preventDefault();r.num.click();}else hit(e);});
 r.num.addEventListener('keyup',e=>{if(e.key===' ')e.preventDefault();});});
{const d=ERR.load(),m=d[slug];if(m){let ch=false;rows.forEach(r=>{const x=m[r.k];if(x&&Object.keys(r.snap).some(k=>x[k]!==r.snap[k])){Object.assign(x,r.snap);ch=true;}
  // علامة على كلمة تغيّرت في النص لا يُعرف موضعها الجديد فتُحذف
  if(x&&x.m){Object.keys(x.m).forEach(k=>{const t=(x[k[0]]||'').split(/\s+/)[+k.slice(1)];if(!t||ERR.bare(t)!==x.m[k]){delete x.m[k];ch=true;}});if(!Object.keys(x.m).length)delete x.m;}});if(ch)ERR.save(d);}}
// وضع التسميع يعيد بناء كلمات البيت أول مرة، فتُلفّ من جديد
{const b=document.getElementById('recite');if(b)b.addEventListener('click',paint);}
paint();ERR.watch(paint);document.addEventListener('verseschange',paint);}
</script>"""

def err_bar(p, what="البيت"):
    title = "أخطاء هذه القصيدة" if what == "البيت" else "أخطاء هذه الصفحة"
    return (f'<div class="ebar" id="ebar" data-slug="{p["slug"]}">اضغط رقم {what} كلما أخطأت في تسميعه، ثم اضغط الكلمة إن أردت تحديد موضع الخطأ.</div>\n'
            f'<details class="epanel" id="epanel" data-title="{esc(p["title"])}"><summary><span>{title}</span><b></b><i class="mk" aria-hidden="true">▾</i></summary><div class="ein"></div></details>\n')

# حذف البيت: زر «حذف أبيات» يفتح وضعًا يصير فيه موضع ▾ في كل بيت زرَّ ✕ (في الخانة نفسها، فلا يتغير عرض البيت ولا خطه).
# الحذف إخفاء في هذا الجهاز (localStorage، المفتاح mahfuzati-hidden) لا من data/، والبيت المحذوف يظهر باهتًا في الوضع نفسه وزره ↩ للاسترجاع.
# عند كل تغيير يُطلق الحدث verseschange فيتبعه البحث والعدّاد والتسميع والاستماع وعدّاد الأخطاء.
DEL_BTN = '<button id="trim" type="button" aria-pressed="false">✕ حذف أبيات</button>\n'
DEL_BAR = ('<div class="tbar" id="tbar" hidden><span>اضغط ✕ بجانب البيت لتحذفه من هذا الجهاز، و↩ لتسترجعه. أرقام الأبيات لا تتغير.</span>'
           '<button type="button" id="untrim">استرجع المحذوف كله</button></div>\n')
DEL_CSS = r"""
.bar #trim[aria-pressed=true]{background:var(--lap);color:#f3e7c4;border-color:var(--lap)}
.tbar{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin:0 0 12px;padding:10px 14px;background:var(--row);border:1px solid var(--gold);border-radius:6px;font-size:15.5px}
.tbar button{font:600 15px "Noto Naskh Arabic",serif;min-height:40px;padding:0 14px;border:1px solid var(--rule);border-radius:4px;background:var(--bg);color:var(--ink);cursor:pointer}
body:not(.trimming) .gone{display:none}
.dx{display:none}
body.trimming :is(.mk,.nomk),body.trimming .v>span:empty{display:none}
body.trimming .dx{display:grid;place-items:center;position:relative;width:26px;height:26px;padding:0;border:1.5px solid var(--err);border-radius:50%;background:none;color:var(--err);font:700 14px/1 system-ui,sans-serif;cursor:pointer;touch-action:manipulation}
.dx::after{content:"";position:absolute;inset:-9px}
.dx:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
body.trimming .gone :is(.num,.s,.a,.t){opacity:.35}
body.trimming .gone .dx{border-color:var(--gold);color:var(--gold)}
@media(max-width:700px){.dx{grid-column:3;grid-row:1/3}.desc .dx{grid-row:1}.v .dx{grid-column:1;grid-row:2}}
@media print{.tbar,.gone,.dx{display:none!important}}
"""
DEL_JS = r"""<script>
{const slug=document.getElementById('ebar').dataset.slug,btn=document.getElementById('trim'),bar=document.getElementById('tbar'),back=document.getElementById('untrim');
const rows=[...document.querySelectorAll('[data-k]')].map(el=>{const b=document.createElement('button');b.type='button';b.className='dx';(el.querySelector('summary')||el).append(b);
 const r={el,b,k:el.dataset.k,name:(el.dataset.w||'البيت')+' '+el.querySelector('.num').textContent.trim()};
 b.onclick=e=>{e.preventDefault();e.stopPropagation();set([r],!el.classList.contains('gone'));};return r;});
const on=()=>document.body.classList.contains('trimming');
function paint(){const g=ERR.gone()[slug]||{};let n=0,ch=false;
 rows.forEach(r=>{const x=!!g[r.k];if(x)n++;if(r.el.classList.contains('gone')!==x){r.el.classList.toggle('gone',x);ch=true;}
  r.b.textContent=x?'↩':'✕';r.b.setAttribute('aria-label',(x?'استرجع ':'احذف ')+r.name);});
 btn.textContent=on()?'✓ تم':'✕ حذف أبيات'+(n?' (المحذوف '+ERR.ar(n)+')':'');btn.setAttribute('aria-pressed',on());bar.hidden=!on();back.hidden=!n;
 if(ch)document.dispatchEvent(new Event('verseschange'));}
function set(rs,x){const d=ERR.gone(),m=d[slug]||(d[slug]={});rs.forEach(r=>{if(x)m[r.k]=1;else delete m[r.k];});if(!Object.keys(m).length)delete d[slug];
 const ok=ERR.saveGone(d);paint();
 ERR.toast((x?'حُذف ':'استُرجع ')+(rs.length>1?'المحذوف كله':rs[0].name)+(ok?'':' (لن يُحفظ: التخزين ممنوع في هذا المتصفح)'),()=>set(rs,!x));}
function mode(v){if(v)[['reciting','recite'],['listening','listen']].forEach(([c,id])=>{if(document.body.classList.contains(c))document.getElementById(id).click();});
 document.body.classList.toggle('trimming',v);paint();}
btn.onclick=()=>mode(!on());
back.onclick=()=>{const rs=rows.filter(r=>r.el.classList.contains('gone'));if(rs.length)set(rs,false);};
['recite','listen'].forEach(id=>{const b=document.getElementById(id);if(b)b.addEventListener('click',()=>{if(on())mode(false);});});
paint();ERR.watch(paint);}
</script>"""

# خانة النص: المحفوظ / قيد الحفظ / المراجعة. الخانة الأولى من الحقل status في data/<slug>.json (done / learning / review)،
# وتغييرها من البطاقة أو من صفحة النص يُحفظ في هذا الجهاز وحده (localStorage، المفتاح mahfuzati-status: {slug: الخانة}).
STATUSES = [("done", "المحفوظ", "ما أتممتُ حفظه"),
            ("learning", "قيد الحفظ", "ما أحفظه الآن أو في الخطة"),
            ("review", "المراجعة", "ما حفظتُه ويحتاج إلى مراجعة")]

def status_of(p):
    st = p.get("status", "learning")
    assert st in [s for s, _, _ in STATUSES], (p["slug"], st)
    return st

def status_seg(p):
    btns = "".join(f'<button type="button" data-v="{s}" aria-pressed="{str(s == status_of(p)).lower()}">{name}</button>' for s, name, _ in STATUSES)
    return f'<div class="seg" role="group" aria-label="خانة «{esc(p["title"])}»" data-slug="{p["slug"]}" data-st="{status_of(p)}" data-title="{esc(p["title"])}">{btns}</div>'

# ورد المراجعة: ما في خانتي المحفوظ والمراجعة ولم تُفتح صفحته منذ سبعة أيام أو أكثر. فتح الصفحة وحده يخرج النص من الورد.
# يوضع بعد ST_LIB. التخزين في الجهاز وحده: mahfuzati-opened = {slug: يوم آخر فتح}، واليوم رقم متسلسل بالتوقيت المحلي.
OPEN_LIB = r"""<script>
const OPENED=(()=>{const K='mahfuzati-opened',WEEK=7;let mem={};
const load=()=>{try{const v=JSON.parse(localStorage.getItem(K)||'{}');return v&&typeof v==='object'?v:{};}catch(_){return mem;}};
const today=()=>{const d=new Date();return Math.floor((d.getTime()-d.getTimezoneOffset()*60000)/864e5);};
const mark=s=>{const d=load();if(d[s]===today())return;d[s]=today();mem=d;try{localStorage.setItem(K,JSON.stringify(d));}catch(_){}};
const age=s=>{const v=load()[s];return Number.isFinite(v)?Math.max(0,today()-v):null;};
const due=n=>n===null||n>=WEEK;
const label=n=>n===null?'لم يُسجَّل فتحه بعد':'آخر فتح: '+(n===0?'اليوم':n===1?'أمس':'قبل '+ERR.plural(n,'يوم','يومين','أيام','يومًا','يوم'));
// التطبيق المثبَّت يبقى مفتوحًا أيامًا، فيُعاد الحساب عند العودة إليه
const watch=f=>{document.addEventListener('visibilitychange',()=>{if(!document.hidden)f();});addEventListener('pageshow',e=>{if(e.persisted)f();});addEventListener('storage',e=>{if(e.key===K||e.key===null)f();});};
return{mark,age,due,label,watch};})();
</script>"""

# في صفحة النص: تسجيل الفتح
OPEN_PAGE_JS = r"""<script>
{const s=document.querySelector('.wrap>.seg').dataset.slug,f=()=>{if(!document.hidden)OPENED.mark(s);};f();document.addEventListener('visibilitychange',f);addEventListener('pageshow',f);}
</script>"""

WIRD_CSS = r"""
.wird{margin:26px 0 0;background:var(--row);border:1px solid var(--rule);border-top:3px double var(--gold);border-bottom:3px double var(--gold);border-radius:6px;padding:14px 18px}
.wird h2{font:700 27px/1.4 Amiri,serif;color:var(--gold);margin:0}
.wird p{color:var(--mut);font-size:15px;line-height:1.8;margin:2px 0 0}
.wird a{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:0 14px;padding:9px 0;border-top:1px solid var(--rule);text-decoration:none}
.wird p+a{margin-top:8px}
.wird b{font:700 20px/1.6 Amiri,serif}.wird a:hover b{color:var(--gold)}
.wird small,.card .opened{color:var(--mut);font-size:14.5px}
.wird small.late,.card .opened.late{color:var(--err)}
@media print{.wird{display:none}}
"""

WIRD_JS = r"""<script>
{const box=document.getElementById('wird'),mk=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;};
const texts=[...document.querySelectorAll('.cardw .seg')].map(g=>{const o=mk('div','opened');g.parentElement.querySelector('.card').append(o);return{g,o,slug:g.dataset.slug,title:g.dataset.title};});
function draw(){const er=ERR.view(),mine=texts.filter(t=>ST.get(t.g)!=='learning');
 texts.forEach(t=>{t.n=OPENED.age(t.slug);t.o.hidden=!mine.includes(t);t.o.textContent=OPENED.label(t.n);t.o.classList.toggle('late',t.n!==null&&OPENED.due(t.n));});
 // الأطول هجرًا أولًا، ثم الأكثر أخطاءً
 const due=mine.filter(t=>OPENED.due(t.n)).sort((a,b)=>(b.n??1e9)-(a.n??1e9)||ERR.sum(er[b.slug])-ERR.sum(er[a.slug]));
 box.replaceChildren(mk('h2','','ورد المراجعة'),mk('p','',!mine.length?'انقل ما حفظتَه إلى خانة «المحفوظ»، فيظهر هنا إذا مرّ أسبوع ولم تفتحه.':due.length?'محفوظات لم تفتحها منذ أسبوع. افتح النص لتراجعه فيخرج من الورد.':'فتحتَ محفوظاتك كلها خلال الأسبوع.'));
 due.forEach(t=>{const a=mk('a');a.href=t.slug+'.html';a.append(mk('b','',t.title),mk('small',t.n===null?'':'late',OPENED.label(t.n)));box.append(a);});}
draw();document.addEventListener('statuschange',draw);OPENED.watch(draw);}
</script>"""

ST_CSS = r"""
.seg{display:grid;grid-template-columns:repeat(3,1fr);border:1px solid var(--rule);border-radius:6px;overflow:hidden;background:var(--bg)}
.seg button{font:600 15px "Noto Naskh Arabic",serif;min-height:44px;padding:0 6px;border:0;border-inline-start:1px solid var(--rule);background:none;color:var(--mut);cursor:pointer;white-space:nowrap;touch-action:manipulation}
.seg button:first-child{border-inline-start:0}
.seg button:hover{color:var(--gold)}
.seg button[aria-pressed=true]{background:var(--lap);color:#f3e7c4}
.seg button:focus-visible{outline:2px solid var(--gold);outline-offset:-3px}
.wrap>.seg{max-width:420px;margin:18px 0 0}
@media print{.seg{display:none}}
"""

# يعتمد على ERR.toast، فيوضع بعد ERR_LIB. كل تغيير يُطلق الحدث statuschange
ST_LIB = r"""<script>
const ST=(()=>{const K='mahfuzati-status',names=__NAMES__;let mem={};
const load=()=>{try{const v=JSON.parse(localStorage.getItem(K)||'{}');return v&&typeof v==='object'?v:{};}catch(_){return mem;}};
const segs=[...document.querySelectorAll('.seg')];
const get=g=>{const v=load()[g.dataset.slug];return Object.hasOwn(names,v)?v:g.dataset.st;};
function paint(){segs.forEach(g=>{const st=get(g);g.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===st));});document.dispatchEvent(new Event('statuschange'));}
function set(g,v){const d=load();if(v===g.dataset.st)delete d[g.dataset.slug];else d[g.dataset.slug]=v;mem=d;let ok=true;try{localStorage.setItem(K,JSON.stringify(d));}catch(_){ok=false;}paint();return ok;}
segs.forEach(g=>g.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const was=get(g),v=b.dataset.v;if(v===was)return;
 const ok=set(g,v);ERR.toast('نُقل إلى «'+names[v]+'»'+(ok?'':' (لن يُحفظ: التخزين ممنوع في هذا المتصفح)'),()=>set(g,was));}));
addEventListener('pageshow',e=>{if(e.persisted)paint();});addEventListener('storage',e=>{if(e.key===K||e.key===null)paint();});
return{ids:Object.keys(names),get,paint};})();
</script>""".replace("__NAMES__", json.dumps({s: n for s, n, _ in STATUSES}, ensure_ascii=False))

# في صفحة النص: رابط الرجوع يقود إلى خانته الحالية
ST_PAGE_JS = r"""<script>
{const g=document.querySelector('.wrap>.seg'),a=document.querySelector('.crumb a');document.addEventListener('statuschange',()=>{a.hash=ST.get(g);});ST.paint();}
</script>"""

def errors_page(poems, site):
    header = (f'<p class="crumb"><a href="index.html">← {esc(site["title"])}</a></p>\n<h1>أخطاء التسميع</h1>\n'
              '<p>كل بيت أخطأت في تسميعه وعدد مرات الخطأ فيه. اضغط البيت لتفتحه في قصيدته.</p>')
    names = json.dumps({p["slug"]: p["title"] for p in poems}, ensure_ascii=False).replace("<", "\\u003c")
    main = ('<div class="bar"><button type="button" id="sortN" aria-pressed="true">الأكثر خطأً أولًا</button>'
            '<button type="button" id="sortO" aria-pressed="false">بترتيب الأبيات</button><span class="count" id="etotal"></span></div>\n'
            '<div id="elist"></div>\n<p class="foot">زر − ينقص خطأً واحدًا بعد أن تتقن البيت. الأعداد محفوظة في هذا الجهاز وحده، '
            'والتطبيق المثبَّت على الشاشة الرئيسية له عدّاد مستقل عن المتصفح.</p>'
            f'<script type="application/json" id="enames">{names}</script>')
    return page(f'أخطاء التسميع · {site["title"]}', "صفحة تجمع الأبيات التي أخطأ المستخدم في تسميعها وعدد مرات الخطأ في كل بيت، مقسومة على القصائد.",
                header, main, ERR_LIB + ERR_LIST + ERRORS_JS, ERR_CSS + ERR_LIST_CSS + ERRORS_CSS, js="")

ERRORS_CSS = r"""
.bar button[aria-pressed=true]{background:var(--lap);color:#f3e7c4;border-color:var(--lap)}
.eh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px;margin:26px 0 8px;scroll-margin-top:12px}
.eh h2{font:700 24px/1.4 Amiri,serif;color:var(--gold);margin:0}.eh h2 a{text-decoration:none}
.eh span{color:var(--mut);font-size:15px}
.eh .ez{margin-inline-start:auto}
"""

ERRORS_JS = r"""<script>
{const names=JSON.parse(document.getElementById('enames').textContent),list=document.getElementById('elist'),total=document.getElementById('etotal');
const sn=document.getElementById('sortN'),so=document.getElementById('sortO');let byN=true;
const mk=ELIST.mk;
function draw(){const d=ERR.view(),slugs=Object.keys(d).filter(s=>ERR.sum(d[s]));list.textContent='';
 slugs.sort((a,b)=>byN?ERR.sum(d[b])-ERR.sum(d[a]):Object.keys(names).indexOf(a)-Object.keys(names).indexOf(b));
 total.textContent=slugs.length?'المجموع: '+ERR.errs(ERR.all(d)):'';
 if(!slugs.length){list.append(mk('p','empty','لا أخطاء مسجّلة. افتح قصيدة واضغط رقم البيت كلما أخطأت في تسميعه.'));return;}
 slugs.forEach(s=>{const h=mk('div','eh');h.id=s;const h2=mk('h2'),l=mk('a','',names[s]||s);l.href=s+'.html';h2.append(l);
  h.append(h2,mk('span','',ELIST.info(d[s])),ELIST.zero(s,d[s],names[s]||s));list.append(h,ELIST.rows(s,d[s],byN,s+'.html'));});}
const sort=v=>{byN=v;sn.setAttribute('aria-pressed',v);so.setAttribute('aria-pressed',!v);draw();};
sn.onclick=()=>sort(true);so.onclick=()=>sort(false);
draw();ERR.watch(draw);{const t=location.hash&&document.getElementById(location.hash.slice(1));if(t)t.scrollIntoView();}}
</script>"""

def poem_page(p, site):
    v0 = next(v for v in p["verses"] if not v.get("head"))
    header = (f'<p class="crumb"><a href="index.html#{status_of(p)}">← {esc(site["title"])}</a></p>\n'
              f'<h1>{esc(p["title"])}</h1>\n<p>{p.get("subtitle","")}</p>\n'
              f'<p class="meta">{meta_line(p)}</p>\n'
              f'<div class="first"><span>{v0["s"]}</span><span>{v0["a"]}</span></div>')
    abtn, apanel, ajs = audio_bits(p)
    rows = []
    key = verse_keys()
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
        rows.append(f'<details class="{cls}" id="b{i}" data-item data-k="{key(v["s"])}"><summary><span class="num{' rednum' if v.get('rednum') else ''}" title="{p.get('extra_title','زيادة ليست في نسختك') if v.get('extra') else esc(v.get('note',''))}">{label}</span>'
                    f'<span class="s">{v["s"]}</span><span class="a">{v["a"]}</span>{mk}</summary>{body}</details>')
    intro = (f'<div class="intro"><b>{esc(p.get("intro_label","تقديم:"))}</b> {p["intro"]}</div>' if p.get("intro") else "")
    main = (f'{status_seg(p)}\n{intro}\n<div class="bar">\n<input id="q" type="search" placeholder="ابحث في الأبيات والشروح (بلا حاجة إلى الحركات)" aria-label="بحث">\n'
            '<button id="openAll" type="button">افتح الشروح كلها</button>\n<button id="closeAll" type="button">اطوِ الشروح كلها</button>\n'
            '<button id="recite" type="button">🎙 تسميع</button>\n' + abtn + DEL_BTN +
            '<span class="count" id="count" data-unit="بيتًا"></span>\n</div>\n' + apanel
            + RECITE_PANEL.format(pages=f'https://v4pv92ds4d-oss.github.io/mahfuzati/{p["slug"]}.html') + '\n' + DEL_BAR + err_bar(p)
            + f'<div class="poem">\n' + "\n".join(rows) + '\n</div>\n'
            + (f'<p class="foot">{p["foot"]}</p>' if p.get("foot") else ""))
    return page(f'{p["title"]} · {site["title"]}', f'صفحة قصيدة «{p["title"]}» لـ{p.get("poet","")}: الأبيات متوالية بصدرها وعجزها، وفي آخر كل بيت علامة ▾ تكشف شرحه تحته. فيها بحث في الأبيات والشروح وزرّا فتح الشروح كلها وطيّها، بطابع مخطوطة مذهّبة لازوردية.', header, main, RECITE_JS + ajs + ERR_LIB + ERR_LIST + ERR_JS + DEL_JS + ST_LIB + ST_PAGE_JS + OPEN_LIB + OPEN_PAGE_JS, RECITE_CSS + (AUDIO_CSS if ajs else "") + ERR_CSS + ERR_LIST_CSS + DEL_CSS + ST_CSS)

def story_page(p, site):
    header = (f'<p class="crumb"><a href="index.html#{status_of(p)}">← {esc(site["title"])}</a></p>\n'
              f'<h1>{esc(p["title"])}</h1>\n<p>{p.get("subtitle","")}</p>\n'
              f'<div class="first"><span>{esc(p.get("first",""))}</span></div>')
    out = []
    key = verse_keys()
    for si, sec in enumerate(p["sections"], 1):
        if sec.get("title"):
            out.append(f'<h2 class="sec">{esc(sec["title"])}</h2>')
        if sec["type"] == "text":
            out.append('<div class="prose">' + "".join(f'<p>{esc(x)}</p>' for x in sec["paras"]) + '</div>')
        elif sec["type"] == "desc":
            rows = []
            if sec.get("lead"):
                rows.append(f'<div class="prose" style="border:0;padding-bottom:0"><p>{esc(sec["lead"])}</p></div>')
            for i, it in enumerate(sec["items"], 1):
                rows.append(f'<details class="b" id="d{i}" data-item data-k="{key(it["t"])}" data-w="الجملة"><summary><span class="num">{ar(i)}</span>'
                            f'<span class="t">{esc(it["t"])}</span><span class="mk" aria-label="الشرح">▾</span></summary>'
                            f'<div class="full">{it["sharh"]}</div></details>')
            out.append('<div class="poem desc">' + "\n".join(rows) + '</div>')
        elif sec["type"] == "verses":
            rows = []
            for i, v in enumerate(sec["verses"], 1):
                if v.get("sharh"):
                    rows.append(f'<details class="b" id="v{si}-{i}" data-item data-k="{key(v["s"])}"><summary><span class="num">{ar(i)}</span><span class="s">{esc(v["s"])}</span>'
                                f'<span class="a">{esc(v["a"])}</span><span class="mk" aria-label="الشرح">▾</span></summary><div class="full">{v["sharh"]}</div></details>')
                else:
                    rows.append(f'<div class="v" id="v{si}-{i}" data-k="{key(v["s"])}"><span class="num">{ar(i)}</span><span class="s">{esc(v["s"])}</span><span class="a">{esc(v["a"])}</span><span></span></div>')
            out.append('<div class="poem">' + "\n".join(rows) + '</div>')
    main = (status_seg(p) + '\n<div class="bar">\n<input id="q" type="search" placeholder="ابحث في النص والشرح" aria-label="بحث">\n'
            '<button id="openAll" type="button">افتح الشروح كلها</button>\n<button id="closeAll" type="button">اطوِ الشروح كلها</button>\n' + DEL_BTN +
            f'<span class="count" id="count" data-unit="{p.get("unit","جمل")}"></span>\n</div>\n' + DEL_BAR + err_bar(p, "البيت أو الجملة") + "\n".join(out)
            + (f'<p class="foot">{p["foot"]}</p>' if p.get("foot") else ""))
    return page(f'{p["title"]} · {site["title"]}', f'صفحة «{p["title"]}»: القصة، ثم الوصف في جمل تحت كل منها علامة ▾ لشرح غريبها، ثم الأبيات، بطابع مخطوطة مذهّبة لازوردية.', header, main, ERR_LIB + ERR_LIST + ERR_JS + DEL_JS + ST_LIB + ST_PAGE_JS + OPEN_LIB + OPEN_PAGE_JS, ERR_CSS + ERR_LIST_CSS + DEL_CSS + ST_CSS)

def index_page(poems, site):
    header = f'<h1>{esc(site["title"])}</h1>\n<p>{esc(site["tagline"])}</p>'
    def card(p):
        note = f'<div class="snote">{esc(p["status_note"])}</div>' if p.get("status_note") else ""
        if p.get("kind") == "story":
            body = (f'<h2>{esc(p["title"])} <span class="cat">{esc(p.get("category",""))}</span></h2>'
                    f'<div class="who">{esc(p.get("poet",""))}</div>'
                    f'<div class="first">{esc(p.get("first",""))}</div>'
                    f'<div class="info">{esc(p.get("info","قصة، ووصف في عشر جمل مشروحة، وأبيات الهاتف وجواب حسان"))}</div>')
        else:
            v0 = next(v for v in p["verses"] if not v.get("head"))
            body = (f'<h2>{esc(p["title"])}</h2><div class="who">{esc(p.get("poet",""))}</div>'
                    f'<div class="first">{v0["s"]} … {v0["a"]}</div>'
                    f'<div class="info">{meta_line({**p,"poet":None})}</div>')
        return (f'<div class="cardw"><a class="card" href="{p["slug"]}.html">{body}{note}</a>{status_seg(p)}</div>')
    cards = "\n".join(card(p) for p in poems)
    main = ('<section class="wird" id="wird" aria-label="ورد المراجعة"></section>\n<nav class="choose" id="choose">'
            + "".join(f'<a class="door" href="#{s}"><span class="dt">{name}</span><span class="dn" id="c-{s}"></span><span class="dd">{dd}</span></a>' for s, name, dd in STATUSES) +
            '<a class="door" href="#errors"><span class="dt">أخطاء التسميع</span><span class="dn" id="c-err"></span><span class="dd">الأبيات التي أخطأت فيها وعدد المرات</span></a>'
            '</nav>\n'
            '<section class="allerr" id="errors" aria-label="أخطاء التسميع في القصائد كلها"></section>\n'
            '<div class="view" id="view" hidden>'
            '<div class="tabs"><a href="#" class="back">← الصفحة الرئيسة</a>'
            + "".join(f'<a href="#{s}" class="tab" data-t="{s}">{name} <span id="n-{s}"></span></a>' for s, name, _ in STATUSES) + '</div>'
            '<div class="bar"><input id="q" type="search" placeholder="ابحث عن قصيدة أو شاعر أو قصة" aria-label="بحث">'
            '<span class="count" id="count" data-unit="صفحة"></span></div>\n'
            + "".join(f'<div class="cards" id="{s}"></div>' for s, _, _ in STATUSES) +
            '<p class="foot">لنقل نص إلى خانة أخرى اضغط اسمها أسفل بطاقته أو في أعلى صفحته، فيُحفظ النقل في هذا الجهاز وحده. '
            'ولتثبيت النقل لكل من يفتح الموقع قل لي في المحادثة: «انقل كذا إلى المحفوظ».</p></div>'
            '<div id="pool" hidden>' + cards + '</div>'
            '<div class="inst" id="inst" hidden><span class="it"></span>'
            '<button type="button" class="ib" hidden>ثبّت التطبيق</button><button type="button" class="ix" aria-label="إغلاق">×</button></div>')
    return page(site["title"], "موقع محفوظات أدبية عربية: فهرس بطاقات في ثلاث خانات، المحفوظ وقيد الحفظ والمراجعة، يُنقل النص بينها بضغطة، مع بحث بالعنوان أو الشاعر، وكل بطاقة تفتح صفحة النص بأبياته وشرح كل بيت مطويًّا تحته. طابع مخطوطة مذهّبة بلون لازوردي وذهبي.", header, main, ERR_LIB + ST_LIB + OPEN_LIB + INDEX_JS + ERR_LIST + INDEX_ERR_JS + WIRD_JS, ERR_CSS + ERR_LIST_CSS + ST_CSS + INDEX_CSS + WIRD_CSS)

INDEX_CSS = r"""
.inst{position:fixed;inset-inline:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:20;display:flex;align-items:center;gap:10px;background:var(--lap);color:#f4ead2;border:1px solid var(--gold);border-radius:10px;padding:10px 14px;font-size:15px;box-shadow:0 6px 24px #0005;max-width:620px;margin:0 auto}
.inst[hidden]{display:none}.inst .it{flex:1}
.inst .ib{font:700 15px "Noto Naskh Arabic",serif;background:#d4a94a;color:#13294b;border:0;border-radius:6px;padding:6px 14px;cursor:pointer}
.inst .ix{background:none;border:0;color:#f1d58e;font-size:24px;line-height:1;cursor:pointer;padding:0 4px}
.cardw{display:flex;flex-direction:column}.cardw .card{flex:1;border-end-start-radius:0;border-end-end-radius:0}
.cardw .seg{border-top:0;border-start-start-radius:0;border-start-end-radius:0}
.cardw[hidden]{display:none}
.snote{color:var(--gold);font-size:14px;margin-top:2px}
.scount{font-size:16px;color:var(--mut);font-weight:400}
.cards:empty::after{content:"لا شيء هنا بعد.";color:var(--mut)}
.choose{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin:30px 0 50px}
.door{display:flex;flex-direction:column;align-items:center;gap:6px;text-decoration:none;background:var(--row);border:1px solid var(--rule);border-top:4px double var(--gold);border-bottom:4px double var(--gold);border-radius:6px;padding:38px 20px}
.door:hover,.door:focus-visible{border-color:var(--gold);background:color-mix(in srgb,var(--gold) 7%,var(--row))}
.door .dt{font:700 38px/1.3 Amiri,serif;color:var(--gold)}
.door .dn{font:700 22px Amiri,serif;color:var(--ink)}
.door .dd{color:var(--mut);font-size:15.5px}
.tabs{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:4px 0 14px}
.tabs a{text-decoration:none;font:600 16px "Noto Naskh Arabic",serif;padding:6px 14px;border-radius:4px;border:1px solid var(--rule);color:var(--ink)}
.tabs a.on{background:var(--lap);color:#f3e7c4;border-color:var(--lap)}
.tabs .back{border:0;color:var(--gold);padding-inline:0;margin-inline-end:auto}
.allerr{margin:0 0 50px;scroll-margin-top:12px}
.allerr h2{font:700 27px/1.4 Amiri,serif;color:var(--gold);margin:0}
.allerr>p{color:var(--mut);font-size:15px;margin:0 0 12px}.allerr>p a{color:var(--gold);font-weight:600}
.epoem>summary{flex-wrap:nowrap}.epoem>summary>span{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 12px}
.epoem>summary b{font:700 20px/1.6 Amiri,serif}.epoem>summary small{color:var(--mut);font-size:14.5px;font-weight:400}
@media(max-width:700px){.choose{gap:12px;margin-top:20px}.door{padding:24px 8px;text-align:center}.door .dt{font-size:27px}.door .dn{font-size:19px}.door .dd{font-size:14px}
 .tabs{gap:8px}.tabs .back{flex:0 0 100%}.tabs .tab{flex:1;padding:8px 2px;text-align:center;font-size:15px;white-space:nowrap}}
"""

INDEX_JS = r"""<script>
{const ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const ws=[...document.querySelectorAll('.cardw')];
const choose=document.getElementById('choose'),view=document.getElementById('view');
const q=document.getElementById('q'),count=document.getElementById('count');
function place(){ws.forEach(w=>document.getElementById(ST.get(w.querySelector('.seg'))).append(w));
 ST.ids.forEach(id=>{const n=document.getElementById(id).children.length;document.getElementById('n-'+id).textContent='('+ar(n)+')';document.getElementById('c-'+id).textContent=n?ERR.plural(n,'نص واحد','نصّان','نصوص','نصًّا','نص'):'لا نصوص';});
 filter();}
function cur(){const h=location.hash.slice(1);return ST.ids.includes(h)?h:null;}
const N=s=>s.replace(/[ً-ٰٟـ]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه');
function filter(){const c=cur();if(!c)return;const box=document.getElementById(c),t=N(q.value.trim());let n=0,all=box.children.length;
 [...box.children].forEach(w=>{const ok=!t||N(w.querySelector('.card').textContent).includes(t);w.hidden=!ok;if(ok)n++;});
 count.textContent=n===all?ar(all)+' صفحة':ar(n)+' من '+ar(all);}
function route(){const c=cur();choose.hidden=document.getElementById('wird').hidden=!!c;view.hidden=!c;
 ST.ids.forEach(id=>{document.getElementById(id).hidden=id!==c;});
 document.querySelectorAll('.tab').forEach(a=>a.classList.toggle('on',a.dataset.t===c));
 if(c){q.value='';filter();}window.scrollTo(0,0);}
q.addEventListener('input',filter);
document.addEventListener('statuschange',place);
addEventListener('hashchange',route);place();route();}
{const box=document.getElementById('inst'),KI='mahfuzati-inst',sa=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
let seen=false;try{seen=!!localStorage.getItem(KI);}catch(_){}
if(box&&!sa&&!seen&&location.protocol==='https:'){const t=box.querySelector('.it'),b=box.querySelector('.ib');
 const ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
 box.querySelector('.ix').onclick=()=>{box.hidden=true;try{localStorage.setItem(KI,'1');}catch(_){}};
 if(ios){t.innerHTML='لتثبيت «بيت القصيدة» تطبيقًا: اضغط زر المشاركة <b>⎙</b> ثم «إضافة إلى الشاشة الرئيسية».';box.hidden=false;}
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();t.textContent='ثبّت «بيت القصيدة» تطبيقًا على جهازك، ويعمل دون إنترنت.';b.hidden=false;box.hidden=false;
  b.onclick=async()=>{e.prompt();try{await e.userChoice;}catch(_){}box.hidden=true;};});
 addEventListener('appinstalled',()=>{box.hidden=true;});}}
</script>"""

INDEX_ERR_JS = r"""<script>
{const box=document.getElementById('errors'),mk=ELIST.mk,open=new Set(),view=document.getElementById('view');
const names=Object.fromEntries([...document.querySelectorAll('.cardw')].map(w=>[w.querySelector('.seg').dataset.slug,w.querySelector('h2').firstChild.textContent.trim()]));
function draw(){const d=ERR.view(),slugs=Object.keys(d).filter(s=>names[s]&&ERR.sum(d[s])).sort((a,b)=>ERR.sum(d[b])-ERR.sum(d[a])),t=slugs.reduce((n,s)=>n+ERR.sum(d[s]),0);
 document.getElementById('c-err').textContent=ERR.errs(t);
 const p=mk('p','',t?ERR.errs(t)+' في القصائد كلها. ':'لا أخطاء مسجّلة. افتح قصيدة واضغط رقم البيت كلما أخطأت في تسميعه.');
 if(t){const l=mk('a','','اعرضها كلها في صفحة واحدة');l.href='errors.html';p.append(l);}
 box.replaceChildren(mk('h2','','أخطاء التسميع'),p);
 slugs.forEach(s=>{const e=mk('details','epoem'),h=mk('summary'),x=mk('span'),k=mk('i','mk','▾'),f=mk('div','eend'),l=mk('a','','افتح القصيدة');k.setAttribute('aria-hidden','true');l.href=s+'.html';
  x.append(mk('b','',names[s]),mk('small','',ELIST.info(d[s])));h.append(x,k);f.append(ELIST.zero(s,d[s],names[s]),l);e.append(h,ELIST.rows(s,d[s],true,s+'.html'),f);
  e.open=open.has(s);e.addEventListener('toggle',()=>{if(e.open)open.add(s);else open.delete(s);});box.append(e);});}
const route=()=>{box.hidden=!view.hidden;if(location.hash==='#errors')box.scrollIntoView();};
draw();ERR.watch(draw);route();addEventListener('hashchange',route);}
</script>"""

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
    (OUT / "errors.html").write_text(errors_page(poems, site), encoding="utf-8")
    write_app(site)
    print("built", len(poems), "poems ->", OUT)

def write_app(site):
    """ملف التعريف (manifest) وعامل الخدمة (sw.js) ليُثبَّت الموقع تطبيقًا ويعمل دون إنترنت."""
    manifest = {
        "name": APP_NAME, "short_name": APP_NAME, "description": site["tagline"],
        "lang": "ar", "dir": "rtl", "start_url": "./", "scope": "./", "id": "./",
        "display": "standalone", "orientation": "any",
        "background_color": "#13294b", "theme_color": "#13294b",
        "icons": [
            {"src": "icons/icon-192.png?v=5", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-512.png?v=5", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-512.png?v=5", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    files = sorted(f.relative_to(OUT).as_posix() for f in OUT.rglob("*")
                   if f.is_file() and f.name not in ("sw.js", ".nojekyll", "404.html")
                   and not f.relative_to(OUT).as_posix().startswith("audio/"))
    h = hashlib.sha1()
    for f in files:
        h.update(f.encode()); h.update((OUT / f).read_bytes())
    sw = SW_JS.replace("__VERSION__", h.hexdigest()[:12]).replace("__FILES__", json.dumps(["./"] + files))
    (OUT / "sw.js").write_text(sw, encoding="utf-8")

# الصفحات: الشبكة أولًا (فيظهر كل تحديث عند الاتصال)، ثم النسخة المخزنة دون اتصال.
# الخطوط والأيقونات: المخزن أولًا. وكل الصفحات تُخزَّن عند التثبيت.
SW_JS = r"""const V='mahfuzati-__VERSION__',FILES=__FILES__;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 const page=r.mode==='navigate'||r.destination==='document';
 if(page){e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));}return res;})
  .catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))));return;}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));}return res;})));});
"""

if __name__ == "__main__":
    main()
