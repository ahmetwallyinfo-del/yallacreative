# الريل: لقطة واحدة متصلة
- `prep.py` الصوت والكلام وشكل الحروف · `bake.mjs` فيزياء المحفظة والبرج · `engine.js` محرك الرندر · `film.js` + `sets.js` المشاهد وحركة الكاميرا واللمبة · `sound.py` المزيكا والمؤثرات · `samples.md` مصادر الأصوات.
- الرندر: `NODE_MODULES_DIR=<node_modules> node render.cjs <out> 1080 9 30 "" 4` وبعده `python sound.py <samples> mix.wav` ودمجهم بـ ffmpeg.
- المجسمات من Poly Haven (CC0)، والمكتبات: three.js و Rapier و Pedalboard.
- صوت المعلق من خطة ElevenLabs المجانية: للمعاينة بس، ولازم يتعمل من خطة مدفوعة قبل النشر.
- الإيقاع: صوت المعلق تسجيل واحد من غير قص (`audio/voice_take3.mp3`)، والسكتات اللي بين الجمل بس هي اللي بتطول. `python pace.py` بيمشّي الصورة ورا الكلام بأنعم سرعة ممكنة (`PAUSE` السكتات، `SLOW` المشاهد اللي تاخد وقت أطول). بعده الرندر، وبعده `sound.py` (`MLEV` مستوى المزيكا).
- القياس: `node read.cjs` كل كلمة بتبقى مقروءة قد إيه، و`motion.py` نعومة حركة الكاميرا.
- الغلاف: `NODE_MODULES_DIR=<node_modules> node thumb.cjs <out> 1080 72` بيطلع تصميمين (`thumb.js`)، والحروف في `data/glyphs_thumb.json`.
