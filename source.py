
import os, time, random, asyncio, requests
from datetime import datetime
from gtts import gTTS
from PIL import Image
import yt_dlp
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.functions.account import UpdateProfileRequest

API_ID = int(os.environ.get("APP_ID") or os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
STRING_SESSION = os.environ.get("STRING_SESSION", "")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")

API_URL = "https://generativelanguage." + "googleapis." + "com/v1beta/interactions"



client = TelegramClient(StringSession(STRING_SESSION), API_ID, API_HASH)

AUTO_REPLY, AUTO_SAVE, WELCOME, AFK = False, True, True, False
AR_MSG = "أهلاً بك، أنا مشغول حالياً وسأرد عليك لاحقاً."
WEL_MSG = "أهلاً بك يا {name} في مجموعتنا، نورت المكان!"
AFK_MSG = "غير متواجد حالياً"

def ask_ai(prompt):
    headers = {"Content-Type": "application/json", "x-goog-api-key": GOOGLE_API_KEY}
    for m in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-4-hydrogen"]:
        try:
            r = requests.post(API_URL, headers=headers, json={"model": m, "input": prompt}, timeout=60)
            if r.ok:
                for i in r.json().get("outputs", []):
                    if "text" in i: return i["text"]
        except Exception: continue
    return "❌ تعذر الاتصال بالذكاء الاصطناعي حالياً."
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.الاوامر$'))
async def help_menu(e):
    await e.edit("👑 **أقسام السورس (10 أقسام):**\n\n🔹 `.فحص` — حالة السورس\n🔹 `.م1` — الذكاء الاصطناعي\n🔹 `.م2` — حفظ الذاتية\n🔹 `.م3` — الترحيب والمجموعات\n🔹 `.م4` — الحماية والرد التلقائي\n🔹 `.م5` — الحساب والمعلومات\n🔹 `.م6` — التنظيف والحذف\n🔹 `.م7` — الترفيه والزخرفة")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م1$'))
async def m1(e): await e.edit("🤖 **م1 الذكاء الاصطناعي:**\n`.سؤال` + نصك\n`.كود` + طلبك\n`.تلخيص` (بالرد)\n`.ترجمة` (بالرد)")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م2$'))
async def m2(e): await e.edit(f"📸 **م2 حفظ الذاتية:** (التلقائي: {'✅' if AUTO_SAVE else '❌'})\n`.حفظ` (بالرد على ذاتية)\n`.الذاتية تشغيل` / `.الذاتية تعطيل`")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م3$'))
async def m3(e): await e.edit(f"👋 **م3 الترحيب والمجموعات:** (الترحيب: {'✅' if WELCOME else '❌'})\n`.الترحيب تشغيل` / `.الترحيب تعطيل`\n`.تعيين_الترحيب` + النص\n`.طرد` (بالرد) | `.تثبيت` (بالرد)")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م4$'))
async def m4(e): await e.edit("🛡️ **م4 الحماية والرد:**\n`.الرد تشغيل` / `.الرد تعطيل`\n`.تعيين_الرد` + النص\n`.نائم` + السبب | `.متواجد`")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م5$'))
async def m5(e): await e.edit("👤 **م5 الحساب:**\n`.ايدي` (أو بالرد)\n`.اسمي` + الاسم\n`.بايو` + النبذة")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م6$'))
async def m6(e): await e.edit("🧹 **م6 التنظيف:**\n`.مسح` + عدد\n`.تنظيف` (بالرد)")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م7$'))
async def m7(e): await e.edit("🎮 **م7 الترفيه:**\n`.زخرفة` + اسمك\n`.حظ` | `.حكمة`\n`.سبام` + عدد + النص")
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.فحص$'))
async def chk(e):
    t = time.time(); m = await e.edit("⚡ جاري الفحص...")
    await m.edit(f"✅ **السورس يعمل بنجاح!**\n⚡ البينج: `{round((time.time()-t)*1000)}ms`\n📸 حفظ الذاتية: `{'مفعل' if AUTO_SAVE else 'معطل'}`")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(سؤال|كود)(?:\s+(.*))?$'))
async def ai_q(e):
    c, q = e.pattern_match.group(1), e.pattern_match.group(2)
    if not q: return await e.edit("⚠️ اكتب طلبك بعد الأمر.")
    await e.edit("⏳ جاري التفكير...")
    await e.edit(f"**النتيجة:**\n{ask_ai(q if c=='سؤال' else 'اكتب كود: '+q)[:3800]}")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(تلخيص|ترجمة)$'))
async def ai_r(e):
    c, r = e.pattern_match.group(1), await e.get_reply_message()
    if not r or not r.text: return await e.edit("⚠️ رد على رسالة نصية.")
    await e.edit("⏳ جاري التنفيذ...")
    await e.edit(ask_ai(f"{'لخص' if c=='تلخيص' else 'ترجم'}:\n{r.text}")[:3800])

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.حفظ$'))
async def sv(e):
    r = await e.get_reply_message()
    if not r or not r.media: return await e.edit("⚠️ رد على وسائط.")
    await e.delete(); p = await r.download_media()
    await client.send_file("me", p, caption="✅ تم حفظ الوسائط")
    if p and os.path.exists(p): os.remove(p)

@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private and e.media))
async def auto_sv(e):
    if AUTO_SAVE and getattr(e.media, 'ttl_seconds', None):
        p = await e.download_media(); s = await e.get_sender()
        await client.send_file("me", p, caption=f"🔥 تم حفظ ذاتية من: {s.first_name}")
        if p and os.path.exists(p): os.remove(p)

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(الذاتية|الترحيب|الرد) (تشغيل|تعطيل)$'))
async def tog(e):
    global AUTO_SAVE, WELCOME, AUTO_REPLY
    k, v = e.pattern_match.group(1), (e.pattern_match.group(2) == "تشغيل")
    if k == "الذاتية": AUTO_SAVE = v
    elif k == "الترحيب": WELCOME = v
    else: AUTO_REPLY = v
    await e.edit(f"✅ تم **{e.pattern_match.group(2)}** {k}.")

@client.on(events.ChatAction)
async def wel(e):
    if WELCOME and (e.user_joined or e.user_added):
        u = await e.get_user()
        if u and not u.bot: await e.reply(WEL_MSG.replace("{name}", f"[{u.first_name}](tg://user?id={u.id})"))

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(تعيين_الترحيب|تعيين_الرد|اسمي|بايو) (.+)'))
async def upd(e):
    global WEL_MSG, AR_MSG
    k, v = e.pattern_match.group(1), e.pattern_match.group(2)
    if k == "تعيين_الترحيب": WEL_MSG = v
    elif k == "تعيين_الرد": AR_MSG = v
    elif k == "اسمي": await client(UpdateProfileRequest(first_name=v))
    elif k == "بايو": await client(UpdateProfileRequest(about=v))
    await e.edit("✅ تم التحديث بنجاح.")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(طرد|تثبيت|ايدي|تنظيف)$'))
async def act(e):
    c, r = e.pattern_match.group(1), await e.get_reply_message()
    if c == "ايدي":
        u = await r.get_sender() if r else await e.get_sender()
        return await e.edit(f"👤 {u.first_name} | 🆔 `{u.id}`")
    if not r: return await e.edit("⚠️ رد على رسالة.")
    if c == "طرد": await client.kick_participant(e.chat_id, r.sender_id); await e.edit("🚫 تم الطرد.")
    elif c == "تثبيت": await r.pin(); await e.edit("📌 تم التثبيت.")
    elif c == "تنظيف":
        await e.delete(); msgs = [m.id async for m in client.iter_messages(e.chat_id, min_id=r.id-1)]
        await client.delete_messages(e.chat_id, msgs)

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(نائم|متواجد)(?:\s+(.*))?$'))
async def afk_c(e):
    global AFK, AFK_MSG
    if e.pattern_match.group(1) == "نائم": AFK, AFK_MSG = True, (e.pattern_match.group(2) or "غير متواجد"); await e.edit(f"💤 وضع عدم التواجد: {AFK_MSG}")
    else: AFK = False; await e.edit("☀️ تم إلغاء وضع عدم التواجد.")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(مسح|زخرفة|حظ|حكمة|سبام)(?:\s+(.*))?$'))
async def fun(e):
    c, a = e.pattern_match.group(1), e.pattern_match.group(2) or ""
    if c == "مسح" and a.isdigit():
        await e.delete(); msgs = await client.get_messages(e.chat_id, limit=int(a), from_user="me"); await client.delete_messages(e.chat_id, msgs)
    elif c == "زخرفة" and a: await e.edit(f"★彡 {a} 彡★\n꧁༒☬ {a} ☬༒꧂\n『 {a} 』")
    elif c == "حظ": await e.edit(f"🎲 حظك اليوم: **{random.randint(1,100)}%**")
    elif c == "حكمة": await e.edit("📜 النجاح هو مجموع محاولات صغيرة تتكرر كل يوم.")
    elif c == "سبام" and len(a.split(" ", 1)) == 2:
        n, t = a.split(" ", 1); await e.delete()
        for _ in range(min(int(n), 15)): await e.respond(t); await asyncio.sleep(0.4)

@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private and not e.sender.bot))
async def inc(e):
    if AFK: await e.reply(f"💤 {AFK_MSG}")
    elif AUTO_REPLY: await e.reply(AR_MSG)


# إعدادات الأقسام الجديدة
MSG_CACHE = {}
ANTI_DELETE = True
CLOCK_ON = False

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م8$'))
async def m8(e):
    await e.edit(f"🕵️ **م8 كاشف المحذوفات والوسائط:** (كاشف الحذف: {'✅' if ANTI_DELETE else '❌'})\n`.المحذوفات تشغيل` / `.المحذوفات تعطيل`\n`.لصورة` (بالرد على ملصق لتحويله لصورة)\n`.نطق` + النص (تحويل النص لرسالة صوتية)")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م9$'))
async def m9(e):
    await e.edit(f"⌚ **م9 الساعة والكتابة الحية:** (الساعة: {'✅' if CLOCK_ON else '❌'})\n`.ساعة تشغيل` / `.ساعة تعطيل` (وقت حي بجانب اسمك)\n`.اكتب` + النص (كتابة متحركة حرفاً بحرف)")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.م10$'))
async def m10(e):
    await e.edit("📥 **م10 التحميل والتاك الجماعي:**\n`.تحميل` + رابط فيديو (يوتيوب/تيك توك/انستغرام)\n`.تاك` + الرسالة (منشن لأعضاء المجموعة)")

# كاشف الرسائل المحذوفة في الخاص
@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private and not e.sender.bot))
async def cache_inc(e):
    if ANTI_DELETE and e.text:
        s = await e.get_sender()
        MSG_CACHE[e.id] = (s.first_name if s else "مجهول", s.id if s else 0, e.text)
        if len(MSG_CACHE) > 200: MSG_CACHE.pop(next(iter(MSG_CACHE)))

@client.on(events.MessageDeleted())
async def on_del(e):
    if not ANTI_DELETE: return
    for mid in e.deleted_ids:
        if mid in MSG_CACHE:
            name, uid, txt = MSG_CACHE.pop(mid)
            await client.send_message("me", f"🗑️ **تم صيد رسالة محذوفة!**\n👤 **المرسل:** {name} (`{uid}`)\n💬 **الرسالة:**\n{txt}")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.المحذوفات (تشغيل|تعطيل)$'))
async def tog_del(e):
    global ANTI_DELETE
    ANTI_DELETE = (e.pattern_match.group(1) == "تشغيل")
    await e.edit(f"🕵️ تم **{e.pattern_match.group(1)}** كاشف الرسائل المحذوفة.")

# تحويل ملصق لصورة ونطق النص
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.لصورة$'))
async def st_img(e):
    r = await e.get_reply_message()
    if not r or not r.sticker: return await e.edit("⚠️ رد على ملصق ثابت.")
    await e.edit("⏳ جاري التحويل...")
    p = await r.download_media()
    img = Image.open(p).convert("RGBA")
    out = p + ".png"; img.save(out, "PNG")
    await client.send_file(e.chat_id, out, reply_to=r.id)
    await e.delete(); os.remove(p); os.remove(out)

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.نطق (.+)'))
async def tts_cmd(e):
    txt = e.pattern_match.group(1)
    await e.delete()
    tts = gTTS(text=txt, lang='ar')
    tts.save("voice.mp3")
    await client.send_file(e.chat_id, "voice.mp3", voice_note=True)
    os.remove("voice.mp3")

# الكتابة الحية والساعة
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.اكتب (.+)'))
async def type_eff(e):
    txt = e.pattern_match.group(1); cur = ""
    for ch in txt:
        cur += ch
        try: await e.edit(cur + " ✍️"); await asyncio.sleep(0.15)
        except Exception: pass
    await e.edit(txt)

async def clock_loop():
    while True:
        if CLOCK_ON:
            now = datetime.now().strftime("%I:%M")
            try: await client(UpdateProfileRequest(last_name=f"| {now}"))
            except Exception: pass
        await asyncio.sleep(60)

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.ساعة (تشغيل|تعطيل)$'))
async def tog_clk(e):
    global CLOCK_ON
    CLOCK_ON = (e.pattern_match.group(1) == "تشغيل")
    if not CLOCK_ON: await client(UpdateProfileRequest(last_name=""))
    await e.edit(f"⌚ تم **{e.pattern_match.group(1)}** الساعة الحية في الاسم.")

# التحميل والتاك الجماعي
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.تحميل (.+)'))
async def dl_vid(e):
    url = e.pattern_match.group(1)
    await e.edit("📥 جاري التحميل من الرابط...")
    opts = {'format': 'best[filesize<45M]/best', 'outtmpl': 'dl_vid.%(ext)s', 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            fn = ydl.prepare_filename(info)
        await client.send_file(e.chat_id, fn, caption="✅ تم التحميل بواسطة السورس")
        await e.delete()
        if os.path.exists(fn): os.remove(fn)
    except Exception as ex:
        await e.edit(f"❌ تعذر التحميل: {ex}")

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.تاك(?:\s+(.*))?$'))
async def tag_all(e):
    if e.is_private: return await e.edit("⚠️ هذا الأمر للمجموعات فقط.")
    msg = e.pattern_match.group(1) or "تنبيه للجميع!"
    await e.delete()
    mentions = []
    async for u in client.iter_participants(e.chat_id, limit=50):
        if not u.bot: mentions.append(f"[{u.first_name}](tg://user?id={u.id})")
    for i in range(0, len(mentions), 5):
        await client.send_message(e.chat_id, f"📢 **{msg}**\n" + " | ".join(mentions[i:i+5]))
        await asyncio.sleep(1)
import web_keepalive

print("🚀 جاري التشغيل...")
client.start()
client.loop.create_task(clock_loop())
print("✅ السورس الخارق (10 أقسام) يعمل الآن بنجاح!")
client.run_until_disconnected()
