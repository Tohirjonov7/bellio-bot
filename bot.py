import asyncio, io, json, os
from datetime import datetime
from zoneinfo import ZoneInfo
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (Message, CallbackQuery, ReplyKeyboardMarkup,
                           KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton)
from google import genai
from google.genai import types

bot = Bot(os.getenv("BOT_TOKEN"))
dp = Dispatcher()
FILE = "users.json"
OWNER_ID =6756591871

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash"  # если ошибка "model not found", замени на актуальную Flash-модель
ai = genai.Client(api_key=GEMINI_KEY) if GEMINI_KEY else None

# ---------------- тексты на трёх языках ----------------
T = {
    "ru": {
        "choose_type": "Что хочешь добавить? 👇\n(второе можно добавить позже через ✏️)",
        "type_lessons": "📚 Расписание уроков", "type_day": "🗓 Расписание дня",
        "ask_lessons": "📚 Отправь расписание уроков текстом или фото 📷\n\nПример текста:\n\nпн:\n08:00 Математика\n08:50 Физика\nвт:\n08:00 Английский\n08:50 История",
        "ask_day": "🗓 Отправь расписание своего дня текстом или фото 📷\n\nПример:\n\n07:00 Подъём\n08:00 Школа\n15:00 Обед\n17:00 Английский\n22:00 Сон",
        "saved_lessons": "Расписание уроков сохранено ✅",
        "saved_day": "Расписание дня сохранено ✅",
        "saved": "Сохранено ✅",
        "ready": "Готово! Жми кнопки внизу 👇",
        "bad_format": "Не понял формат 😕\nПример:\nпн:\n08:00 Математика",
        "no_lessons": "Сначала добавь расписание уроков (кнопка ✏️)",
        "no_lessons_day": "уроков нет 🎉",
        "no_day": "Расписание дня ещё не добавлено (кнопка ✏️)",
        "choose_lang": "Выбери язык 🌐",
        "lang_changed": "Язык изменён ✅",
        "edit_which": "Что изменить или добавить?",
        "hint": "Используй кнопки внизу 👇",
        "edit_lessons": "📚 Уроки", "edit_day": "🗓 День",
        "pick_day": "Какой день изменить?",
        "whole_lessons": "🔄 Всё расписание",
        "empty": "(пусто)",
        "tap_item": "Нажми на пункт, чтобы изменить его, или добавь новый 👇",
        "add": "➕ Добавить", "replace_list": "🔄 Заменить список",
        "send_item": "Отправь новый текст для этого пункта.\nЧтобы удалить его, отправь «-»",
        "send_add": "Отправь, что добавить (можно несколько строк)",
        "send_repl": "Отправь новый список целиком",
        "today": "Сегодня", "tomorrow": "Завтра", "yesterday": "Вчера",
        "my_day": "Твой день",
        "btn_today": "📚 Уроки сегодня", "btn_yesterday": "⬅️ Вчера", "btn_tomorrow": "Завтра ➡️",
        "btn_day": "🗓 Мой день", "btn_edit": "✏️ Изменить", "btn_lang": "🌐 Язык",
        "days": ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
        "p_wait": "🔍 Читаю фото...",
        "p_off": "Распознавание фото пока не включено. Отправь расписание текстом.",
        "p_fail": "Не получилось распознать 😕 Сделай фото ровнее и ярче или отправь текстом.",
        "p_ok": "Распознал ✅ Проверь, всё ли верно. Если есть ошибки, поправь через ✏️",
    },
    "uz": {
        "choose_type": "Nimani qo'shmoqchisiz? 👇\n(ikkinchisini keyin ✏️ orqali qo'shish mumkin)",
        "type_lessons": "📚 Dars jadvali", "type_day": "🗓 Kun tartibi",
        "ask_lessons": "📚 Dars jadvalingizni matn yoki rasm 📷 ko'rinishida yuboring\n\nMatn misoli:\n\ndushanba:\n08:00 Matematika\n08:50 Fizika\nseshanba:\n08:00 Ingliz tili\n08:50 Tarix",
        "ask_day": "🗓 Kun tartibingizni matn yoki rasm 📷 ko'rinishida yuboring\n\nMisol:\n\n07:00 Uyg'onish\n08:00 Maktab\n15:00 Tushlik\n17:00 Ingliz tili\n22:00 Uyqu",
        "saved_lessons": "Dars jadvali saqlandi ✅",
        "saved_day": "Kun tartibi saqlandi ✅",
        "saved": "Saqlandi ✅",
        "ready": "Tayyor! Pastdagi tugmalarni bosing 👇",
        "bad_format": "Formatni tushunmadim 😕\nMisol:\ndushanba:\n08:00 Matematika",
        "no_lessons": "Avval dars jadvalini qo'shing (✏️ tugmasi)",
        "no_lessons_day": "darslar yo'q 🎉",
        "no_day": "Kun tartibi hali qo'shilmagan (✏️ tugmasi)",
        "choose_lang": "Tilni tanlang 🌐",
        "lang_changed": "Til o'zgartirildi ✅",
        "edit_which": "Nimani o'zgartiramiz yoki qo'shamiz?",
        "hint": "Pastdagi tugmalardan foydalaning 👇",
        "edit_lessons": "📚 Darslar", "edit_day": "🗓 Kun tartibi",
        "pick_day": "Qaysi kunni o'zgartiramiz?",
        "whole_lessons": "🔄 Butun jadval",
        "empty": "(bo'sh)",
        "tap_item": "O'zgartirish uchun bandni bosing yoki yangisini qo'shing 👇",
        "add": "➕ Qo'shish", "replace_list": "🔄 Ro'yxatni almashtirish",
        "send_item": "Bu band uchun yangi matn yuboring.\nO'chirish uchun «-» yuboring",
        "send_add": "Nimani qo'shishni yuboring (bir necha qator mumkin)",
        "send_repl": "Yangi ro'yxatni to'liq yuboring",
        "today": "Bugun", "tomorrow": "Ertaga", "yesterday": "Kecha",
        "my_day": "Sizning kuningiz",
        "btn_today": "📚 Bugungi darslar", "btn_yesterday": "⬅️ Kecha", "btn_tomorrow": "Ertaga ➡️",
        "btn_day": "🗓 Mening kunim", "btn_edit": "✏️ O'zgartirish", "btn_lang": "🌐 Til",
        "days": ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"],
        "p_wait": "🔍 Rasmni o'qiyapman...",
        "p_off": "Rasmni tanish funksiyasi hali yoqilmagan. Jadvalni matn qilib yuboring.",
        "p_fail": "Taniy olmadim 😕 Rasmni tekisroq va yorqinroq oling yoki matn qilib yuboring.",
        "p_ok": "Tanidim ✅ To'g'riligini tekshiring. Xato bo'lsa, ✏️ orqali tuzating",
    },
    "en": {
        "choose_type": "What do you want to add? 👇\n(you can add the other one later with ✏️)",
        "type_lessons": "📚 Lesson schedule", "type_day": "🗓 Daily routine",
        "ask_lessons": "📚 Send your lesson schedule as text or a photo 📷\n\nText example:\n\nmon:\n08:00 Math\n08:50 Physics\ntue:\n08:00 English\n08:50 History",
        "ask_day": "🗓 Send your daily routine as text or a photo 📷\n\nExample:\n\n07:00 Wake up\n08:00 School\n15:00 Lunch\n17:00 English\n22:00 Sleep",
        "saved_lessons": "Lesson schedule saved ✅",
        "saved_day": "Daily routine saved ✅",
        "saved": "Saved ✅",
        "ready": "All set! Use the buttons below 👇",
        "bad_format": "I didn't get the format 😕\nExample:\nmon:\n08:00 Math",
        "no_lessons": "Add your lesson schedule first (✏️ button)",
        "no_lessons_day": "no lessons 🎉",
        "no_day": "Daily routine is not added yet (✏️ button)",
        "choose_lang": "Choose your language 🌐",
        "lang_changed": "Language changed ✅",
        "edit_which": "What do you want to change or add?",
        "hint": "Use the buttons below 👇",
        "edit_lessons": "📚 Lessons", "edit_day": "🗓 Routine",
        "pick_day": "Which day do you want to change?",
        "whole_lessons": "🔄 Whole schedule",
        "empty": "(empty)",
        "tap_item": "Tap an item to change it, or add a new one 👇",
        "add": "➕ Add", "replace_list": "🔄 Replace list",
        "send_item": "Send the new text for this item.\nTo delete it, send \"-\"",
        "send_add": "Send what to add (several lines are fine)",
        "send_repl": "Send the whole new list",
        "today": "Today", "tomorrow": "Tomorrow", "yesterday": "Yesterday",
        "my_day": "Your day",
        "btn_today": "📚 Today's lessons", "btn_yesterday": "⬅️ Yesterday", "btn_tomorrow": "Tomorrow ➡️",
        "btn_day": "🗓 My day", "btn_edit": "✏️ Edit", "btn_lang": "🌐 Language",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "p_wait": "🔍 Reading the photo...",
        "p_off": "Photo recognition is not enabled yet. Please send the schedule as text.",
        "p_fail": "I couldn't read it 😕 Take a straighter, brighter photo or send text.",
        "p_ok": "Recognized ✅ Please check it. If something is wrong, fix it via ✏️",
    },
}

BTN_KEYS = ["today", "yesterday", "tomorrow", "day", "edit", "lang"]
ALL_BTN = {T[l]["btn_" + k]: k for l in T for k in BTN_KEYS}

# начала названий дней на трёх языках
PREF = {"пн": 0, "по": 0, "вт": 1, "ср": 2, "чт": 3, "че": 3, "пт": 4, "пя": 4,
        "сб": 5, "су": 5, "вс": 6, "во": 6,
        "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
        "du": 0, "se": 1, "ch": 2, "pa": 3, "ju": 4, "sh": 5, "ya": 6}

def day_index(head):
    h = head.strip().lower()
    for p, i in PREF.items():
        if h.startswith(p):
            return i
    return None

# ---------------- хранение ----------------
def load():
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}

def save():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False)

users = load()

def user(uid):
    u = users.setdefault(str(uid), {"lang": None, "lessons": None, "day": None, "awaiting": None})
    if isinstance(u.get("day"), str):  # старый формат: текст -> список строк
        u["day"] = [x.strip() for x in u["day"].splitlines() if x.strip()]
    return u

# target: "l0".."l6" = уроки дня недели, "r" = режим дня
def get_list(u, tg):
    if tg == "r":
        return list(u.get("day") or [])
    return list((u.get("lessons") or {}).get(tg[1:], []))

def set_list(u, tg, lst):
    if tg == "r":
        u["day"] = lst or None
    else:
        if u.get("lessons") is None:
            u["lessons"] = {}
        if lst:
            u["lessons"][tg[1:]] = lst
        else:
            u["lessons"].pop(tg[1:], None)

# ---------------- клавиатуры ----------------
def menu_kb(u):
    t = T[u["lang"]]
    rows = []
    if u["lessons"]:
        rows.append([KeyboardButton(text=t["btn_today"])])
        rows.append([KeyboardButton(text=t["btn_yesterday"]), KeyboardButton(text=t["btn_tomorrow"])])
    if u["day"]:
        rows.append([KeyboardButton(text=t["btn_day"])])
    rows.append([KeyboardButton(text=t["btn_edit"]), KeyboardButton(text=t["btn_lang"])])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

lang_kb = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
    InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
    InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
]])

CHOOSE_ALL = "🌐 Tilni tanlang / Выбери язык / Choose language"

def type_kb(t):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["type_lessons"], callback_data="edit:lessons")],
        [InlineKeyboardButton(text=t["type_day"], callback_data="edit:day")],
    ])

def edit_kb(t):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t["edit_lessons"], callback_data="em:l"),
        InlineKeyboardButton(text=t["edit_day"], callback_data="em:r"),
    ]])

# ---------------- разбор текста ----------------
def parse_lessons(text):
    data, current = {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        head, _, rest = line.partition(":")
        idx = day_index(head) if len(head) <= 14 else None
        if idx is not None:
            current = str(idx)
            data[current] = [x.strip() for x in rest.split(",") if x.strip()]
        elif current:
            data[current].append(line)
    return data

def lines_of(text):
    return [x.strip() for x in text.splitlines() if x.strip()]

# ---------------- команды ----------------
@dp.message(Command("start"))
async def start(m: Message):
    u = user(m.from_user.id)
    u["name"] = m.from_user.full_name
    u["username"] = m.from_user.username
    if not u["lang"]:
        save()
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    u["awaiting"] = None
    save()
    if not u["lessons"] and not u["day"]:
        return await m.answer(T[u["lang"]]["choose_type"], reply_markup=type_kb(T[u["lang"]]))
    await m.answer(T[u["lang"]]["ready"], reply_markup=menu_kb(u))

@dp.message(Command("stats"))
async def stats(m: Message):
    if m.from_user.id != OWNER_ID:
        return
    langs = {}
    for u in users.values():
        langs[u["lang"]] = langs.get(u["lang"], 0) + 1
    lines = [f"👥 Всего пользователей: {len(users)}", f"🌐 Языки: {langs}", ""]
    for uid, u in users.items():
        lines.append(f"• {u.get('name', '?')} (@{u.get('username') or 'нет'})")
    await m.answer("\n".join(lines))

@dp.message(Command("lang"))
async def cmd_lang(m: Message):
    u = user(m.from_user.id)
    if not u["lang"]:
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    await m.answer(T[u["lang"]]["choose_lang"], reply_markup=lang_kb)

@dp.message(Command("edit"))
async def cmd_edit(m: Message):
    u = user(m.from_user.id)
    if not u["lang"]:
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    await m.answer(T[u["lang"]]["edit_which"], reply_markup=edit_kb(T[u["lang"]]))

# ---------------- язык ----------------
@dp.callback_query(F.data.startswith("lang:"))
async def set_lang(c: CallbackQuery):
    lang = c.data.split(":")[1]
    u = user(c.from_user.id)
    u["lang"] = lang
    u["awaiting"] = None
    save()
    t = T[lang]
    if not u["lessons"] and not u["day"]:
        await c.message.answer(t["choose_type"], reply_markup=type_kb(t))
    else:
        await c.message.answer(t["lang_changed"], reply_markup=menu_kb(u))
    await c.answer()

# ---------------- полная замена / первая настройка ----------------
@dp.callback_query(F.data.startswith("edit:"))
async def edit_full(c: CallbackQuery):
    u = user(c.from_user.id)
    what = c.data.split(":")[1]
    u["awaiting"] = "edit_" + what
    save()
    await c.message.answer(T[u["lang"]]["ask_" + what])
    await c.answer()

# ---------------- изменение по частям ----------------
async def show_list(msg, u, tg):
    t = T[u["lang"]]
    lst = get_list(u, tg)
    title = t["my_day"] if tg == "r" else t["days"][int(tg[1:])]
    body = "\n".join(f"{n + 1}. {x}" for n, x in enumerate(lst)) if lst else t["empty"]
    rows = [[InlineKeyboardButton(text=f"{n + 1}. {x[:30]}", callback_data=f"ei:{tg}:{n}")]
            for n, x in enumerate(lst)]
    rows.append([InlineKeyboardButton(text=t["add"], callback_data=f"ea:{tg}"),
                 InlineKeyboardButton(text=t["replace_list"], callback_data=f"er:{tg}")])
    await msg.answer(f"📝 {title}:\n\n{body}\n\n{t['tap_item']}",
                     reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))

@dp.callback_query(F.data.startswith(("em:", "ed:", "ei:", "ea:", "er:")))
async def parts(c: CallbackQuery):
    u = user(c.from_user.id)
    t = T[u["lang"]]
    kind, _, rest = c.data.partition(":")
    if kind == "em":
        if rest == "l":
            if not u["lessons"]:
                u["awaiting"] = "edit_lessons"
                save()
                await c.message.answer(t["ask_lessons"])
            else:
                btns = [InlineKeyboardButton(text=t["days"][i][:3], callback_data=f"ed:l{i}") for i in range(7)]
                rows = [btns[:4], btns[4:],
                        [InlineKeyboardButton(text=t["whole_lessons"], callback_data="edit:lessons")]]
                await c.message.answer(t["pick_day"], reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        else:
            if not u["day"]:
                u["awaiting"] = "edit_day"
                save()
                await c.message.answer(t["ask_day"])
            else:
                await show_list(c.message, u, "r")
    elif kind == "ed":
        await show_list(c.message, u, rest)
    elif kind == "ei":
        tg, n = rest.rsplit(":", 1)
        u["awaiting"] = f"item:{tg}:{n}"
        save()
        await c.message.answer(t["send_item"])
    elif kind == "ea":
        u["awaiting"] = f"add:{rest}"
        save()
        await c.message.answer(t["send_add"])
    elif kind == "er":
        u["awaiting"] = f"repl:{rest}"
        save()
        await c.message.answer(t["send_repl"])
    await c.answer()

# ---------------- показ уроков ----------------
async def show_lessons(m: Message, u, offset, label_key):
    t = T[u["lang"]]
    if not u["lessons"]:
        return await m.answer(t["no_lessons"])
    now = datetime.now(ZoneInfo("Asia/Tashkent"))
    idx = (now.weekday() + offset) % 7
    lessons = u["lessons"].get(str(idx))
    name = t["days"][idx]
    if not lessons:
        return await m.answer(f"{t[label_key]} ({name}): {t['no_lessons_day']}")
    await m.answer(f"📚 {t[label_key]} · {name}:\n\n" + "\n".join(lessons))

@dp.message(F.text.in_(set(ALL_BTN)))
async def buttons(m: Message):
    u = user(m.from_user.id)
    if not u["lang"]:
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    t = T[u["lang"]]
    key = ALL_BTN[m.text]
    if key == "today":
        await show_lessons(m, u, 0, "today")
    elif key == "tomorrow":
        await show_lessons(m, u, 1, "tomorrow")
    elif key == "yesterday":
        await show_lessons(m, u, -1, "yesterday")
    elif key == "day":
        if u["day"]:
            await m.answer(f"🗓 {t['my_day']}:\n\n" + "\n".join(u["day"]))
        else:
            await m.answer(t["no_day"])
    elif key == "edit":
        await m.answer(t["edit_which"], reply_markup=edit_kb(t))
    elif key == "lang":
        await m.answer(t["choose_lang"], reply_markup=lang_kb)

# ---------------- распознавание фото ----------------
LESSON_PROMPT = (
    "This is a photo of a school timetable. Return ONLY valid JSON like "
    '{"0": ["08:00 Math", "08:50 Physics"], "1": [], "2": [], "3": [], "4": [], "5": [], "6": []} '
    "where keys 0 to 6 are Monday to Sunday. Keep subject names in the original language. "
    "Include the lesson time if it is visible. Days without lessons get an empty list. No other text."
)
DAY_PROMPT = (
    "This is a photo of a daily routine. Return ONLY a valid JSON list of strings, "
    'one per item, like ["07:00 Wake up", "08:00 School"]. Keep the original language. No other text.'
)

def ask_ai(image_bytes, prompt):
    resp = ai.models.generate_content(
        model=MODEL,
        contents=[types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"), prompt],
    )
    text = resp.text.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(text)

@dp.message(F.photo)
async def photo_in(m: Message):
    u = user(m.from_user.id)
    if not u["lang"]:
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    t = T[u["lang"]]
    aw = u["awaiting"]
    if aw and aw.split(":")[0] in ("item", "add", "repl"):
        return await m.answer(t["hint"], reply_markup=menu_kb(u))
    if not ai:
        return await m.answer(t["p_off"])
    await m.answer(t["p_wait"])
    buf = io.BytesIO()
    await bot.download(m.photo[-1], destination=buf)
    routine = aw in ("day", "edit_day")
    try:
        data = await asyncio.to_thread(ask_ai, buf.getvalue(), DAY_PROMPT if routine else LESSON_PROMPT)
        if routine:
            lst = [str(x).strip() for x in data if str(x).strip()]
            if not lst:
                raise ValueError("empty")
            u["day"] = lst
            shown = f"🗓 {t['my_day']}:\n\n" + "\n".join(lst)
        else:
            lessons = {k: [str(x) for x in v] for k, v in data.items()
                       if k in {"0", "1", "2", "3", "4", "5", "6"} and v}
            if not lessons:
                raise ValueError("empty")
            u["lessons"] = lessons
            shown = "\n\n".join(f"📚 {t['days'][int(k)]}:\n" + "\n".join(v)
                                for k, v in sorted(lessons.items()))
        u["awaiting"] = None
        save()
    except Exception as e:
        print("AI error:", e)
        return await m.answer(t["p_fail"])
    await m.answer(shown)
    await m.answer(t["p_ok"], reply_markup=menu_kb(u))

# ---------------- приём текста ----------------
@dp.message(F.text)
async def text_in(m: Message):
    u = user(m.from_user.id)
    if not u["lang"]:
        return await m.answer(CHOOSE_ALL, reply_markup=lang_kb)
    t = T[u["lang"]]
    aw = u["awaiting"]
    if aw in ("lessons", "edit_lessons"):
        data = parse_lessons(m.text)
        if not data:
            return await m.answer(t["bad_format"])
        u["lessons"] = data
        u["awaiting"] = None
        save()
        await m.answer(t["saved_lessons"] + "\n" + t["ready"], reply_markup=menu_kb(u))
    elif aw in ("day", "edit_day"):
        u["day"] = lines_of(m.text) or None
        u["awaiting"] = None
        save()
        await m.answer(t["saved_day"] + "\n" + t["ready"], reply_markup=menu_kb(u))
    elif aw and aw.split(":")[0] in ("item", "add", "repl"):
        parts_ = aw.split(":")
        kind, tg = parts_[0], parts_[1]
        lst = get_list(u, tg)
        if kind == "item":
            n = int(parts_[2])
            if n < len(lst):
                if m.text.strip() == "-":
                    del lst[n]
                else:
                    lst[n] = m.text.strip()
        elif kind == "add":
            lst += lines_of(m.text)
        else:
            lst = lines_of(m.text)
        set_list(u, tg, lst)
        u["awaiting"] = None
        save()
        await m.answer(t["saved"], reply_markup=menu_kb(u))
        await show_list(m, u, tg)
    else:
        await m.answer(t["hint"], reply_markup=menu_kb(u))

asyncio.run(dp.start_polling(bot))