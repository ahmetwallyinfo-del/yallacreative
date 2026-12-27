# الريل: لقطة واحدة متصلة
- `prep.py` الصوت والكلام وشكل الحروف · `bake.mjs` فيزياء المحفظة والبرج · `engine.js` محرك الرندر · `film.js` + `sets.js` المشاهد وحركة الكاميرا واللمبة · `sound.py` المزيكا والمؤثرات · `samples.md` مصادر الأصوات.
- الرندر: `NODE_MODULES_DIR=<node_modules> node render.cjs <out> 1080 9 30 "" 4` وبعده `python sound.py <samples> mix.wav` ودمجهم بـ ffmpeg.
- المجسمات من Poly Haven (CC0)، والمكتبات: three.js و Rapier و Pedalboard.
- صوت المعلق من خطة ElevenLabs المجانية: للمعاينة بس، ولازم يتعمل من خطة مدفوعة قبل النشر.
- الإيقاع: `data/holds.json` فيه الوقفات البطيئة (بعد أنهي كلمة، أنهي لحظة، كام ثانية). بعد أي تعديل فيه شغّل `python retime.py`، وبعدها الرندر، وبعدها `sound.py`. و`node read.cjs` بيقيس كل كلمة بتبقى مقروءة قد إيه.
