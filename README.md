# موقع «محفوظاتي الأدبية»

- `site.json`: اسم الموقع ووصفه وترتيب القصائد (`poems`: قائمة slugs).
- `data/<slug>.json`: قصيدة واحدة: slug, title, poet, era, meter, rhyme, subtitle, intro_label, intro, foot, verses[{s: الصدر, a: العجز, sharh: HTML الشرح أو ""}].
- `build.py`: `python3 build.py` يولّد `docs/index.html` و`docs/<slug>.html` (كل صفحة مستقلة تعمل دون إنترنت).
- النشر: Claude Artifact https://claude.ai/artifact/FGcuSwuBYJCj9mDHq7yiyQ (slug 738e397e-0527-4272-b724-c6c1d9676aab)، يُعاد نشر ملفات docs/ بأسماءها نفسها.

إضافة قصيدة: اكتب data/<slug>.json ← أضف slug إلى site.json ← build.py ← انشر index.html و<slug>.html.

## التطبيق «بيت القصيدة» (PWA)
الموقع نفسه يُثبَّت تطبيقًا على الجوال والحاسوب ويعمل دون إنترنت:
- `docs/manifest.webmanifest` و`docs/sw.js` يولّدهما `build.py` (دالة `write_app`)، وتتغير نسخة المخزن تلقائيًّا مع كل بناء.
- الخطوط محلية في `docs/fonts/` (Amiri وNoto Naskh Arabic، رخصة OFL)، والأيقونات في `docs/icons/`.
- في وضع التطبيق يظهر الاسم «بيت القصيدة» بدل اسم الموقع.
- التثبيت: iPhone/iPad من Safari: زر المشاركة ← «إضافة إلى الشاشة الرئيسية». Android/الحاسوب من Chrome أو Edge: زر «ثبّت التطبيق» أو قائمة المتصفح.

## الاستماع (تسجيل صوتي مطابق للأبيات)
- ضع التسجيل في `docs/audio/<slug>.mp3` (MP3 أحادي 64k، لأنه يعمل في كل المتصفحات وفي نسخة Claude: `ffmpeg -i in.mp4 -vn -ac 1 -c:a libmp3lame -b:a 64k out.mp3`).
- فرّغه بـ faster-whisper بتوقيت الكلمات (large-v3-turbo، word_timestamps=True) إلى JSON، ثم: `python3 align_audio.py <slug> tr.json audio/<slug>.mp3 [المنشد]` فيكتب `audio.times` في data/<slug>.json ويطبع ما لم يطابق.
- يظهر زر «🎧 استماع» في الصفحة: من بيت إلى بيت، وتكرار البيت والمقطع، والسرعة، والضغط على رقم البيت. يُحمَّل الصوت عند أول تشغيل ويُخزَّن للعمل دون إنترنت (لا يدخل في التخزين المسبق).

## عدّاد أخطاء التسميع
- رقم البيت (أو الجملة) في كل صفحة زر: كل ضغطة تزيد خطأً، والعدد شارة حمراء فوق الدائرة (`position:absolute`، فلا يتغير عرض البيت ولا خطه)، ومع كل ضغطة زر «تراجع».
- `docs/errors.html` يولّدها `build.py` (دالة `errors_page`): الأبيات مقسومة على القصائد بعدد الأخطاء، مع إنقاص (−) وتصفير.
- التخزين في المتصفح وحده: `localStorage["mahfuzati-errors"]`، ومفتاح البيت من حروف صدره (`verse_keys`) لا من ترتيبه، فإدراج بيت جديد لا يزيح الأعداد. تغيير حروف الصدر يفصل البيت عن عدده السابق.
- في وضع «استماع» يبقى الضغط على الرقم لتشغيل التسجيل من البيت.
