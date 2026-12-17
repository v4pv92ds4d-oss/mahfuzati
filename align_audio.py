#!/usr/bin/env python3
"""يطابق تسجيلًا صوتيًّا بأبيات قصيدة ويكتب التوقيتات في data/<slug>.json (الحقل audio.times).
المدخل: تفريغ faster-whisper بتوقيت الكلمات (JSON: [{"w": [[بداية, نهاية, كلمة], ...]}, ...]).
الاستعمال: python3 align_audio.py <slug> <tr.json> <audio/src> [اسم المنشد]
يطبع الأبيات التي لم يجدها في التسجيل، والمواضع التي في التسجيل وليست في الصفحة.
"""
import json, re, sys, pathlib, difflib
ROOT = pathlib.Path(__file__).resolve().parent

def norm(t):
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", t)
    t = re.sub(r"[إأآٱ]", "ا", t).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ء", "")
    return re.sub(r"[^\u0621-\u064A]", "", t)

def main(slug, trf, src, by=None):
    df = ROOT / "data" / f"{slug}.json"
    p = json.loads(df.read_text(encoding="utf-8"))
    words = [w for seg in json.load(open(trf, encoding="utf-8")) for w in seg["w"]]
    # نص التفريغ حرفًا حرفًا، ولكل حرف رقم كلمته
    tx, tw = [], []
    for k, (a, b, w) in enumerate(words):
        for ch in norm(w):
            tx.append(ch); tw.append(k)
    tx = "".join(tx)
    # نص القصيدة، ولكل حرف رقم بيته (رقم العنصر في verses من ١)
    px, pv, ids = [], [], []
    for i, v in enumerate(p["verses"], 1):
        if v.get("head"):
            continue
        ids.append(i)
        for ch in norm(v["s"] + v["a"]):
            px.append(ch); pv.append(i)
    px = "".join(px)
    sm = difflib.SequenceMatcher(None, px, tx, autojunk=False)
    hit = {}  # بيت -> [(موضع في البيت, كلمة)]
    matched_t = [False] * len(tx)
    for a, b, n in sm.get_matching_blocks():
        for j in range(n):
            if n >= 3:
                hit.setdefault(pv[a + j], []).append(tw[b + j]); matched_t[b + j] = True
    lens = {i: pv.count(i) for i in ids}
    times, missing = {}, []
    for i in ids:
        h = hit.get(i, [])
        if len(h) < 0.4 * lens[i]:
            missing.append(i); continue
        times[i] = [words[min(h)][0], words[max(h)][1]]
    # النهاية: إلى بداية البيت التالي، بلا صمت طويل
    keys = sorted(times)
    for k, i in enumerate(keys):
        st, en = times[i]
        nx = times[keys[k + 1]][0] if k + 1 < len(keys) else None
        en = min(en + 0.6, nx) if nx else en + 0.8
        times[i] = [round(max(st - 0.15, 0), 2), round(en, 2)]
    # ما في التسجيل وليس في الصفحة: كلمات متتالية لم تطابق
    extra, run = [], []
    for k, (a, b, w) in enumerate(words):
        cs = [j for j, t in enumerate(tw) if t == k]
        if cs and not any(matched_t[j] for j in cs):
            run.append(k)
        else:
            if len(run) >= 4: extra.append(run)
            run = []
    if len(run) >= 4: extra.append(run)
    p["audio"] = {"src": src, **({"by": by} if by else {}), "times": {str(i): times[i] for i in keys}}
    df.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    nums = {i: n for n, i in enumerate(ids, 1)}
    print(f"طوبق {len(times)} من {len(ids)} بيتًا")
    for i in missing:
        print("ليس في التسجيل: البيت", nums[i], p["verses"][i-1]["s"])
    for r in extra:
        print(f"في التسجيل وليس في الصفحة ({words[r[0]][0]:.1f}–{words[r[-1]][1]:.1f} ث):", "".join(words[k][2] for k in r))

if __name__ == "__main__":
    main(*sys.argv[1:])
