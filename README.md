# موقع «محفوظاتي الشعرية»

- `site.json`: اسم الموقع ووصفه وترتيب القصائد (`poems`: قائمة slugs).
- `data/<slug>.json`: قصيدة واحدة: slug, title, poet, era, meter, rhyme, subtitle, intro_label, intro, foot, verses[{s: الصدر, a: العجز, sharh: HTML الشرح أو ""}].
- `build.py`: `python3 build.py` يولّد `docs/index.html` و`docs/<slug>.html` (كل صفحة مستقلة تعمل دون إنترنت).
- النشر: Claude Artifact https://claude.ai/artifact/FGcuSwuBYJCj9mDHq7yiyQ (slug 738e397e-0527-4272-b724-c6c1d9676aab)، يُعاد نشر ملفات docs/ بأسماءها نفسها.

إضافة قصيدة: اكتب data/<slug>.json ← أضف slug إلى site.json ← build.py ← انشر index.html و<slug>.html.
