"""Uzbek (Latin script) user-facing texts and button labels."""

BTN_PRACTICE = "📚 Mavzular bo'yicha mashq"
BTN_QUIZ = "📝 Test (quiz) rejimi"
BTN_EXAM = "🎫 Sessiya bileti (imtihon)"
BTN_MISTAKES = "❌ Xatolar ustida ishlash"
BTN_FORMULAS = "📖 Asosiy formulalar"
BTN_STATS = "📊 Mening statistikam"
BTN_HELP = "ℹ️ Yordam"
BTN_HOME = "🏠 Bosh menyu"
BTN_NEXT = "⏭ Keyingi"
BTN_SOLUTION = "💡 Yechimni ko'rish"
BTN_MIXED = "🔀 Aralash (barcha mavzular)"
BTN_CANCEL_QUIZ = "❌ Testni tugatish"
BTN_NEW_QUIZ = "📝 Yangi test"
BTN_SKIP_EXAM = "⏭ O'tkazib yuborish"
BTN_FINISH_EXAM = "🛑 Imtihonni yakunlash"
BTN_CONTINUE_EXAM = "▶️ Imtihonni davom ettirish"
BTN_NEW_EXAM = "🎫 Yangi bilet olish"

WELCOME_TEXT = (
    "👋 Assalomu alaykum, <b>{name}</b>!\n\n"
    "Fizika fanidan sessiya va imtihonlarga tayyorlovchi botga xush kelibsiz.\n"
    "Quyidagi bo'limlardan birini tanlang:"
)

MAIN_MENU_TEXT = "🏠 <b>Bosh menyu</b>\n\nKerakli bo'limni tanlang:"

HELP_TEXT = (
    "ℹ️ <b>Botdan foydalanish bo'yicha qo'llanma</b>\n\n"
    "1️⃣ <b>Mavzular bo'yicha mashq</b> — mavzuni tanlab, sonli, matnli va test "
    "masalalarini bosqichma-bosqich yeching. Har bir javobdan so'ng to'liq yechim beriladi.\n"
    "2️⃣ <b>Test (quiz) rejimi</b> — Telegram quiz so'rovnomalari orqali 5, 10 yoki 20 ta "
    "test savolidan iborat tezkor sinovdan o'ting.\n"
    "3️⃣ <b>Sessiya bileti (imtihon)</b> — barcha 4 bo'limdan aralashtirilgan nazariy savol "
    "va masalalar, vaqt hisobi, yakuniy baho va xatolar tahlili.\n"
    "4️⃣ <b>Xatolar ustida ishlash</b> — oldin xato yechilgan savollarni qayta mashq qilib, "
    "to'g'ri yechmaguncha mustahkamlang.\n"
    "5️⃣ <b>Asosiy formulalar</b> — barcha bo'limlar bo'yicha asosiy qonun va formulalar konspekti.\n"
    "6️⃣ <b>Mening statistikam</b> — umumiy aniqlik, mavzular kesimidagi natijalar va "
    "oxirgi 5 ta urinishni ko'ring.\n\n"
    "Buyruqlar:\n"
    "/start — Bosh menyu\n"
    "/exam — Sessiya bileti (imtihon)\n"
    "/mistakes — Xatolar ustida ishlash\n"
    "/formulas — Asosiy formulalar\n"
    "/stats — Mening statistikam\n"
    "/help — Yordam"
)

NO_TOPICS_TEXT = "⚠️ Hozircha faol mavzular yoki masalalar mavjud emas."
NO_PROBLEMS_IN_TOPIC_TEXT = "⚠️ Bu mavzuda hozircha faol masalalar yo'q."
NO_QUIZ_PROBLEMS_TEXT = "⚠️ Tanlangan bo'limda test (variantli) savollar hozircha mavjud emas."

CHOOSE_PRACTICE_TOPIC_TEXT = "📚 <b>Mavzular bo'yicha mashq</b>\n\nMavzuni tanlang:"
CHOOSE_QUIZ_TOPIC_TEXT = (
    "📝 <b>Test (quiz) rejimi</b>\n\n"
    "Qaysi mavzu bo'yicha test ishlamoqchisiz?"
)
CHOOSE_QUIZ_LENGTH_TEXT = (
    "📝 <b>Test savollari sonini tanlang</b>\n\n"
    "Bo'lim: <b>{topic_name}</b>"
)

STALE_BUTTON_TEXT = "⚠️ Bu masala eskirgan yoki allaqachon yakunlangan."
HINT_USE_MENU_TEXT = (
    "ℹ️ Hozir faol masala yo'q.\n"
    "Mashq yoki test boshlash uchun /start buyrug'idan yoki quyidagi menyudan foydalaning."
)

ERROR_GENERIC_TEXT = (
    "❌ Kutilmagan xatolik yuz berdi. Iltimos, birozdan keyin qayta urinib ko'ring."
)

ACTIVE_QUIZ_EXISTS_TEXT = (
    "⚠️ Sizda hozir tugallanmagan test mavjud.\n"
    "Avval joriy test savoliga javob bering yoki uni tugating."
)

QUIZ_CANCELLED_TEXT = "🛑 Joriy test to'xtatildi."

ADMIN_BROADCAST_USAGE = (
    "ℹ️ Foydalanish tartibi:\n"
    "<code>/broadcast Xabar matni</code>"
)

FORMULAS_MENU_TEXT = (
    "📖 <b>Asosiy formulalar va qonunlar konspekti</b>\n\n"
    "Sessiyadan oldin tezkor takrorlash uchun bo'limni tanlang:"
)

NO_MISTAKES_TEXT = (
    "🎉 <b>Ajoyib!</b>\n\n"
    "Sizda tuzatilmagan xatolar qolmadi (yoki hali xato javob berilmagan).\n"
    "Bilimingizni tekshirish uchun test yoki sessiya biletini ishlab ko'ring!"
)

EXAM_INTRO_TEXT = (
    "🎫 <b>Sessiya bileti (imtihon simulyatori)</b>\n\n"
    "Haqiqiy imtihondagi kabi barcha 4 ta bo'limdan (Mexanika, Molekulyar fizika, "
    "Elektromagnetizm, Tebranishlar va to'lqinlar) aralash <b>nazariy testlar</b> hamda "
    "<b>hisoblash masalalari</b> tushadi.\n\n"
    "• Javoblar va to'liq tahlil imtihon yakunida ko'rsatiladi.\n"
    "• Barcha javoblar statistikangizga yoziladi.\n\n"
    "Bilet turini tanlang:"
)

EXAM_ACTIVE_EXISTS_TEXT = (
    "⚠️ Sizda hozir tugallanmagan <b>sessiya bileti</b> mavjud.\n"
    "Avval joriy imtihonni davom ettiring yoki yakunlang."
)

EXAM_EMPTY_TEXT = "⚠️ Sessiya bileti tuzish uchun yetarli faol masalalar topilmadi."


def difficulty_label(level: int) -> str:
    """Return Uzbek difficulty label with stars."""
    stars = "⭐" * max(1, min(3, level))
    names = {1: "Oson", 2: "O'rtacha", 3: "Qiyin"}
    return f"{stars} ({names.get(level, 'Oson')})"


def quiz_rating_message(percentage: float) -> str:
    """Return an encouraging Uzbek rating message based on quiz percentage."""
    if percentage >= 90:
        return "🏆 A'lo natija! Sessiyaga a'lo darajada tayyorsiz!"
    if percentage >= 70:
        return "👏 Yaxshi natija! Yana biroz mashq qilsangiz yanada zo'r bo'ladi."
    if percentage >= 50:
        return "👍 Qoniqarli natija. Mavzularni yana takrorlab chiqing."
    return "📖 Ko'proq mashq qilishingiz kerak. Bo'limlar bo'yicha mashq qilib ko'ring!"


def exam_grade_label(percentage: float) -> str:
    """Return 5-point university exam grade in Uzbek based on score percentage."""
    if percentage >= 86:
        return "🏆 5 (A'lo)"
    if percentage >= 71:
        return "👏 4 (Yaxshi)"
    if percentage >= 56:
        return "👍 3 (Qoniqarli)"
    return "📖 2 (Qayta topshirish)"
