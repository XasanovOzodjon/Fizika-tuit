# Fizika Sessiyaga Tayyorlovchi Telegram Bot (`@Tuit_app`)

O'zbek tilida (lotin yozuvida) ishlaydigan, Muhammad al-Xorazmiy nomidagi Toshkent axborot texnologiyalari universiteti (TATU) Fizika kafedrasining 4 ta amaliy qo'llanmasi asosida talabalarni sessiya va imtihonlarga tayyorlovchi Telegram bot.

## Asosiy imkoniyatlar

- **📚 Mavzular bo'yicha mashq (`/start` → bo'lim tanlash):**
  - 4 ta bo'limda jami **208 ta** savol va masala (har bir bo'limda 52 tadan: 36 ta test, 12 ta sonli, 4 ta matnli).
  - Sonli javoblarda vergul/nuqta (`2,5` / `2.5`) va o'lchov birligi (`2.5 m`) moslashuvchan tekshiriladi.
  - Har bir javobdan so'ng to'g'ri javob va qadamba-qadam **yechim** ko'rsatiladi.
- **📝 Test (Quiz) rejimi:**
  - Alohida bo'lim yoki **Aralash (barcha mavzular)** bo'yicha **5, 10 yoki 20 ta** savoldan iborat Telegram quiz so'rovnomalari.
  - Yakunda foizli natija va baholash xabari beriladi.
- **🎫 Sessiya bileti — imtihon simulyatori (`/exam`):**
  - **Standart bilet (8 savol · 15 daqiqa)** va **Kengaytirilgan bilet (12 savol · 25 daqiqa)**.
  - Barcha 4 bo'limdan aralashtirilgan nazariy testlar hamda sonli/matnli hisoblash masalalari.
  - Yakunda 5 ballik baho (`5 A'lo` / `4 Yaxshi` / `3 Qoniqarli` / `2 Qayta topshirish`), sarflangan vaqt, bo'limlar kesimidagi natija va xato qilingan savollar tahlili.
- **❌ Xatolar ustida ishlash (`/mistakes`):**
  - Oldin xato javob berilgan savollarni alohida ro'yxat sifatida qayta mashq qilish; to'g'ri yechilgan savollar ro'yxatdan chiqariladi.
- **📖 Asosiy formulalar konspekti (`/formulas`):**
  - Har bir bo'lim uchun 3 tadan jami **12 ta** maxsus chizilgan PNG formula kartochkalari (tepa-past kasrlar, ildiz va vektor belgilari bilan) hamda bezatilgan Telegram HTML izohlar.
- **📊 Statistika va Admin panel (`/stats`, `/admin`, `/broadcast`):**
  - Foydalanuvchining umumiy aniqligi, mavzular kesimidagi natijalar va oxirgi 5 ta urinish.
  - Administratorlar uchun umumiy statistika va foydalanuvchilarga ommaviy xabar yuborish.

## Qamrab olingan mavzular va qo'llanmalar

Barcha savol-masalalar va formulalar [`Mavzular va misollar/`](Mavzular%20va%20misollar/) papkasidagi 4 ta PDF qo'llanma asosida tayyorlangan:

| # | Bo'lim | Savollar soni | Manba qo'llanma |
| --- | --- | --- | --- |
| 1 | **Mexanika** | 52 (36 test, 12 sonli, 4 matnli) | `Mavzular va misollar/Mexanika metodichka (4).pdf` |
| 2 | **Molekulyar fizika va termodinamika** | 52 (36 test, 12 sonli, 4 matnli) | `Mavzular va misollar/Молекуляр физика 4-кисм Масала.pdf` |
| 3 | **Elektromagnetizm** | 52 (36 test, 12 sonli, 4 matnli) | `Mavzular va misollar/ELEKTROMAGNETIZMDAN_MASALALAR_2019-compress0.pdf` |
| 4 | **Tebranishlar va to'lqinlar** | 52 (36 test, 12 sonli, 4 matnli) | `Mavzular va misollar/TEBRANISHLAR VA TO'LQINLAR. 4-QISM (ORIGINAL).pdf` |

## Texnologiyalar

- Python 3.11+ (sinovdan o'tgan: Python 3.14)
- `python-telegram-bot` v20+ (async `Application`, `PollAnswerHandler`)
- Django ORM (standalone, SQLite ma'lumotlar bazasi)

## Loyiha tuzilishi

```text
Fizika bot/
├── config/                  # Standalone Django sozlamalari
├── data/
│   ├── config.py            # .env dan BOT_TOKEN va ADMIN_IDS o'qish
│   ├── problems.json        # 208 ta masala va testlar bazasi
│   └── formulas_img/        # 12 ta tayyor formula kartochkasi (PNG)
├── filters/                 # Admin tekshiruvi filtri
├── handlers/
│   ├── errors/              # Global xatoliklar qayta ishlovchisi
│   └── users/               # start, practice, quiz, exam, formulas, stats, admin, fallback
├── keyboards/inline/        # Inline tugmalar va menyular
├── Mavzular va misollar/    # 4 ta asosiy PDF uslubiy qo'llanmalar
├── middlewares/             # Har bir update da foydalanuvchini ro'yxatdan o'tkazish
├── quiz/                    # Django modellari (Topic, Problem, Choice, BotUser, Attempt) va boshqaruv buyruqlari
├── states/                  # Foydalanuvchi holatlari (mashq, quiz, sessiya bileti)
├── utils/                   # Javob tekshiruvchi, formulalar ma'lumotlari, statistika, matnlar
├── .env_simple.txt          # Muhit o'zgaruvchilari namunasi
├── loader.py                # Telegram Application yaratuvchisi
├── main.py                  # Asosiy ishga tushirish nuqtasi
├── manage.py                # Django CLI boshqaruv fayli
└── requirements.txt         # Python kutubxonalari
```

## O'rnatish va ishga tushirish

1. **Virtual muhit yarating va paketlarni o'rnating:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Muhit o'zgaruvchilarini sozlang:**
   `.env_simple.txt` asosida loyiha ildizida `.env` faylini yarating:
   ```env
   BOT_TOKEN=123456789:ABCDEF_your_bot_token_here
   ADMIN_IDS=12345678
   ```

3. **Ma'lumotlar bazasini tayyorlang va masalalarni yuklang:**
   ```bash
   python manage.py migrate
   python manage.py import_problems data/problems.json
   ```

4. **Botni ishga tushiring:**
   ```bash
   python manage.py runbot
   ```

## Yangi masalalar qo'shish

`data/problems.json` faylini tahrirlang va quyidagi buyruqni qayta ishga tushiring:

```bash
python manage.py import_problems data/problems.json
```

Buyruq idempotent bo'lib, mavjud masalalarni `(topic.slug, text)` bo'yicha yangilaydi va dublikat yaratmaydi.
