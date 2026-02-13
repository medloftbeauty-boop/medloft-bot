#!/usr/bin/env python3
"""
MEDLÔFT Beauty Couture — Telegram Booking Bot
Bilingual (English / Русский) with inline keyboard navigation.
Redirects users to Fresha for actual appointment booking.

Usage:
    1. pip install python-telegram-bot --break-system-packages
    2. Set your bot token:  export MEDLOFT_BOT_TOKEN="your-token-here"
    3. python medloft_bot.py
"""

import os
import logging
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)
from telegram.constants import ParseMode

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Bot Token ────────────────────────────────────────────────────────────────
TOKEN = os.environ.get("MEDLOFT_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ─── Fresha Booking URLs ─────────────────────────────────────────────────────
FRESHA_BASE = "https://www.fresha.com/book-now/gl-beauty-kvdjhhjj"
FRESHA_ALL = f"{FRESHA_BASE}/all-offer?id=242996&share=true&pId=227020"
FRESHA_HAIR = f"{FRESHA_BASE}/services?lid=242996&oiid=sv%3A18114674&share=true&pId=227020"
FRESHA_NAILS = f"{FRESHA_BASE}/services?lid=242996&oiid=sv%3A16431671&share=true&pId=227020"
FRESHA_AESTHETICS = f"{FRESHA_BASE}/services?lid=242996&oiid=sv%3A16329861&share=true&pId=227020"

# ─── Salon Info ───────────────────────────────────────────────────────────────
SALON_LAT = 34.694236755371094
SALON_LON = 33.08540725708008
GOOGLE_MAPS = "https://maps.google.com/?daddr=Georgiou%20A%27%2020%2C%20Shop%20C%2CD%2C%20Limassol%2C%204047"
PHONE = "+35725380222"
WHATSAPP = "https://wa.me/35799111331"
INSTAGRAM = "https://instagram.com/medloft_beauty_couture"
WEBSITE = "https://medloft-beauty.com"
BOUTIQUE = "https://medloft-boutique.com"
TELEGRAM_CONTACT = "https://t.me/Liudmila_Godunova"

# ─── Translations ─────────────────────────────────────────────────────────────
T = {
    "en": {
        "welcome": (
            "✨ <b>Welcome to MEDLÔFT Beauty Couture</b> ✨\n\n"
            "Luxury Hair, Nails & Aesthetics in Limassol, Cyprus\n"
            "⭐ 5.0 rating · 948+ reviews on Fresha\n\n"
            "Choose an option below:"
        ),
        "btn_services": "💆 Our Services",
        "btn_prices": "💰 Prices & Deals",
        "btn_book": "📅 Book Now",
        "btn_contact": "📞 Contact Us",
        "btn_location": "📍 Location & Hours",
        "btn_team": "👩‍🎨 Our Team",
        "btn_lang": "🇷🇺 Русский",
        "btn_back": "⬅️ Back to Menu",
        "btn_back_services": "⬅️ Back to Services",

        # Service categories
        "services_title": (
            "💆 <b>Our Services</b>\n\n"
            "We offer 264 services across these categories.\n"
            "Tap a category to see details:"
        ),
        "cat_hair": "💇 Hair Couture",
        "cat_nails": "💅 Nail Atelier",
        "cat_face": "🧖 Facial Treatments",
        "cat_body": "💆 Body & Massage",
        "cat_aesthetics": "✨ Aesthetic Enhancements",
        "cat_him": "🧔 For Him",

        # Hair details
        "hair_detail": (
            "💇 <b>HAIR COUTURE</b>\n\n"
            "🔹 <b>Haircuts</b>\n"
            "   The Scissor's Edge — from €70 (50 min–1h 5 min)\n"
            "   Men's Cut — from €30\n"
            "   Children's Cut — from €20\n\n"
            "🔹 <b>Hair Coloring</b>\n"
            "   Full Color — from €80\n"
            "   Highlights / Balayage — from €120\n"
            "   Toner / Gloss — from €50\n\n"
            "🔹 <b>Hair Art & Style</b>\n"
            "   Blow Dry & Styling — from €35\n"
            "   Bridal / Event Styling — from €80\n\n"
            "🔹 <b>Hair Treatments</b>\n"
            "   Keratin Treatment — from €150\n"
            "   Hair Botox / Reconstruction — from €80\n\n"
            "🔹 <b>Hair Texture</b>\n"
            "   Smoothing / Straightening — from €120\n\n"
            "💈 <b>Barbershop</b>\n"
            "   Beard Trim & Grooming — from €15\n\n"
            "<i>Exact prices depend on hair length and service chosen.</i>"
        ),

        # Nails details
        "nails_detail": (
            "💅 <b>NAIL ATELIER</b>\n\n"
            "🔹 <b>Ultimate Hands</b>\n"
            "   Top Master Manicure — from €45 (45 min–1h 50 min)\n"
            "   Gel / Shellac Manicure — from €40\n"
            "   BIAB / Builder Gel — from €50\n"
            "   Nail Extensions (Sculpted) — from €65\n"
            "   Japanese Luster Manicure — from €45\n\n"
            "🔹 <b>Ultimate Feet</b>\n"
            "   Total Pedicure — from €65 (1h 5 min–1h 50 min)\n"
            "   Gel Pedicure — from €55\n"
            "   Japanese Luster Pedicure — from €50\n\n"
            "🔹 <b>Nail Art & Design</b>\n"
            "   Nail Art / Add-Ons — from €5\n"
            "   Couture Design — from €10\n\n"
            "<i>Prices are starting points; may vary with complexity.</i>"
        ),

        # Facial details
        "face_detail": (
            "🧖 <b>FACIAL TREATMENTS</b>\n\n"
            "🔹 <b>Classic Facials</b>\n"
            "   Deep Cleansing Facial — from €65\n"
            "   Hydrating / Glow Facial — from €75\n"
            "   VALMONT Customized Face Care — from €120\n"
            "   mesoestetic Facial — from €85\n\n"
            "🔹 <b>Advanced Facials</b>\n"
            "   Chemical Peel — from €60\n"
            "   Microdermabrasion — from €70\n"
            "   LED Light Therapy — from €50\n\n"
            "🔹 <b>Eye, Neck & Décolleté</b>\n"
            "   Eye Contour Treatment — from €45\n"
            "   Neck & Décolleté Treatment — from €55\n\n"
            "🔹 <b>Cosmetology</b>\n"
            "   Permanent Make Up — from €200\n\n"
            "<i>A consultation can be arranged to choose the best treatment for you.</i>"
        ),

        # Body details
        "body_detail": (
            "💆 <b>BODY & MASSAGE</b>\n\n"
            "🔹 <b>Massages</b>\n"
            "   Relaxing / Swedish Massage — from €65\n"
            "   Deep Tissue Massage — from €75\n"
            "   Aromatherapy Massage — from €75\n"
            "   Back Massage (30 min) — from €40\n"
            "   Royal Thai Massage — from €85\n"
            "   Traditional Thai Massage — from €85\n"
            "   Shirodhara Oil Pouring — from €95\n\n"
            "🔹 <b>Body Treatments</b>\n"
            "   Detoxifying Polish (Vagheggi Scrub, 40 min) — €40\n"
            "   THALION Amazon Peeling (40 min) — €50\n"
            "   Fat Burning & Slimming (50 min) — €65\n"
            "   AROSHA Body Treatments — from €70\n"
            "   Pressotherapy — from €40\n\n"
            "🔹 <b>Spa Packages</b>\n"
            "   ⚡ <b>DEAL:</b> Stress Relief: Back Massage + Pressotherapy — €79 (Save 31%!)\n"
            "   Peaks of Slimness VALMONT (1h) — €95\n"
            "   Serene Renaissance Package — from €120\n"
            "   Lunchbreak Escape — from €80\n"
            "   Revitalizing Getaway — from €150\n\n"
            "<i>Ask about our seasonal spa specials!</i>"
        ),

        # Aesthetics details
        "aesthetics_detail": (
            "✨ <b>AESTHETIC ENHANCEMENTS</b>\n\n"
            "🔹 <b>Lash & Brow</b>\n"
            "   Lash Lift & Tint — from €50\n"
            "   Eyebrow Shaping & Tint — from €20\n"
            "   Lash Extensions — from €80\n\n"
            "🔹 <b>Epilation & Wax</b>\n"
            "   LYCON Wax (various zones) — from €10\n"
            "   Full Body Wax — from €80\n\n"
            "🔹 <b>Permanent Makeup</b>\n"
            "   Eyebrows PMU — from €200\n"
            "   Lips PMU — from €200\n\n"
            "<i>All treatments performed by certified professionals.</i>"
        ),

        # For Him
        "him_detail": (
            "🧔 <b>FOR HIM</b>\n\n"
            "🔹 Men's Haircut & Styling — from €30\n"
            "🔹 Beard Trim & Grooming — from €15\n"
            "🔹 Hair + Beard Combo — from €40\n"
            "🔹 Japanese Luster Manicure (Men) — from €40\n"
            "🔹 Japanese Luster Pedicure (Men) — from €45\n"
            "🔹 Deep Tissue Massage — from €75\n"
            "🔹 Men's Facial — from €65\n"
            "🔹 Back Wax — from €25\n\n"
            "<i>Grooming excellence in a refined setting.</i>"
        ),

        # Prices & Deals
        "prices_title": (
            "💰 <b>Popular Services & Deals</b>\n\n"
            "⭐ <b>Featured</b>\n"
            "   💅 Top Master Manicure — from €45\n"
            "   🦶 Total Pedicure — from €65\n"
            "   ✂️ The Scissor's Edge — from €70\n\n"
            "🔥 <b>Current Deal</b>\n"
            "   🧘 Stress Relief: Back Massage + Pressotherapy\n"
            "      <b>€79</b> <s>€115</s> — <b>Save 31%!</b>\n\n"
            "🎁 <b>More Options</b>\n"
            "   🎫 Memberships — bundle your appointments & save\n"
            "   🎁 Gift Cards — treat yourself or a friend\n\n"
            "For the full list of 264 services, tap <b>Book Now</b> below."
        ),

        # Booking
        "book_title": (
            "📅 <b>Book Your Appointment</b>\n\n"
            "Choose a category to book directly on Fresha,\n"
            "or tap <b>All Services</b> to browse everything:"
        ),
        "btn_book_all": "📋 All Services",
        "btn_book_hair": "💇 Book Hair",
        "btn_book_nails": "💅 Book Nails",
        "btn_book_aesthetics": "✨ Book Aesthetics",
        "btn_book_category": "📅 Book This Category",

        # Contact
        "contact_title": (
            "📞 <b>Contact MEDLÔFT</b>\n\n"
            f"📞 Phone: <a href='tel:{PHONE}'>+357 25 380 222</a>\n"
            f"💬 WhatsApp: <a href='{WHATSAPP}'>+357 99 111 331</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CONTACT}'>@Liudmila_Godunova</a>\n"
            f"📸 Instagram: <a href='{INSTAGRAM}'>@medloft_beauty_couture</a>\n"
            f"🌐 Website: <a href='{WEBSITE}'>medloft-beauty.com</a>\n"
            f"🛍 Online Boutique: <a href='{BOUTIQUE}'>medloft-boutique.com</a>"
        ),

        # Location & Hours
        "location_title": (
            "📍 <b>Location & Opening Hours</b>\n\n"
            "🏢 <b>MEDLÔFT Beauty Couture</b>\n"
            "Georgiou A' 20, Shop C,D\n"
            "Germasogeia, Limassol 4047, Cyprus\n\n"
            "🕐 <b>Opening Hours</b>\n"
            "   Mon – Fri:  9:00 AM – 7:00 PM\n"
            "   Saturday:   9:00 AM – 6:00 PM\n"
            "   Sunday:     Closed\n\n"
            "170 m² luxury salon over 3 floors with 7 treatment rooms."
        ),
        "btn_map": "🗺 Open in Google Maps",
        "btn_send_location": "📍 Send Location",

        # Team
        "team_title": (
            "👩‍🎨 <b>Our Team</b>\n\n"
            "💇 <b>Svetlana</b> — Hair Artist ⭐ 5.0\n"
            "💇 <b>Elena</b> — Hair Artist ⭐ 5.0\n"
            "💈 <b>Svetlana</b> — Barber\n"
            "💅 <b>Anna</b> — Nail Technician ⭐ 5.0\n"
            "💅 <b>Doria</b> — Nail Tech / Esthetician\n"
            "🧖 <b>Diana</b> — Cosmetologist ⭐ 4.9\n"
            "💆 <b>Katerina</b> — Esthetician / Masseuse ⭐ 5.0\n"
            "💆 <b>Maria</b> — Beautician / Therapist ⭐ 5.0\n"
            "🏢 <b>Laima</b> — Spa Manager / Administrator\n\n"
            "<i>Book with your preferred specialist on Fresha.</i>"
        ),
    },

    # ── Russian ───────────────────────────────────────────────────────────────
    "ru": {
        "welcome": (
            "✨ <b>Добро пожаловать в MEDLÔFT Beauty Couture</b> ✨\n\n"
            "Люксовые услуги для волос, ногтей и эстетики в Лимассоле, Кипр\n"
            "⭐ Рейтинг 5.0 · 948+ отзывов на Fresha\n\n"
            "Выберите опцию:"
        ),
        "btn_services": "💆 Наши услуги",
        "btn_prices": "💰 Цены и акции",
        "btn_book": "📅 Записаться",
        "btn_contact": "📞 Контакты",
        "btn_location": "📍 Адрес и часы работы",
        "btn_team": "👩‍🎨 Наша команда",
        "btn_lang": "🇬🇧 English",
        "btn_back": "⬅️ Главное меню",
        "btn_back_services": "⬅️ Назад к услугам",

        "services_title": (
            "💆 <b>Наши услуги</b>\n\n"
            "Мы предлагаем 264 услуги в следующих категориях.\n"
            "Нажмите на категорию для подробностей:"
        ),
        "cat_hair": "💇 Салон красоты: Волосы",
        "cat_nails": "💅 Ногтевой салон",
        "cat_face": "🧖 Уход за лицом",
        "cat_body": "💆 Тело и массаж",
        "cat_aesthetics": "✨ Эстетические процедуры",
        "cat_him": "🧔 Для него",

        "hair_detail": (
            "💇 <b>САЛОН: ВОЛОСЫ</b>\n\n"
            "🔹 <b>Стрижки</b>\n"
            "   The Scissor's Edge — от €70 (50 мин–1ч 5 мин)\n"
            "   Мужская стрижка — от €30\n"
            "   Детская стрижка — от €20\n\n"
            "🔹 <b>Окрашивание</b>\n"
            "   Полное окрашивание — от €80\n"
            "   Мелирование / Балаяж — от €120\n"
            "   Тонирование — от €50\n\n"
            "🔹 <b>Укладка</b>\n"
            "   Укладка феном — от €35\n"
            "   Свадебная / вечерняя — от €80\n\n"
            "🔹 <b>Лечение волос</b>\n"
            "   Кератиновое выпрямление — от €150\n"
            "   Ботокс для волос — от €80\n\n"
            "🔹 <b>Текстура волос</b>\n"
            "   Разглаживание — от €120\n\n"
            "💈 <b>Барбершоп</b>\n"
            "   Стрижка бороды — от €15\n\n"
            "<i>Точные цены зависят от длины волос.</i>"
        ),

        "nails_detail": (
            "💅 <b>НОГТЕВОЙ САЛОН</b>\n\n"
            "🔹 <b>Маникюр</b>\n"
            "   Топ Мастер Маникюр — от €45 (45 мин–1ч 50 мин)\n"
            "   Гель / Шеллак — от €40\n"
            "   BIAB / Builder Gel — от €50\n"
            "   Наращивание ногтей — от €65\n"
            "   Японский маникюр — от €45\n\n"
            "🔹 <b>Педикюр</b>\n"
            "   Тотальный педикюр — от €65 (1ч 5 мин–1ч 50 мин)\n"
            "   Гель педикюр — от €55\n"
            "   Японский педикюр — от €50\n\n"
            "🔹 <b>Дизайн ногтей</b>\n"
            "   Нейл-арт — от €5\n"
            "   Авторский дизайн — от €10\n\n"
            "<i>Цены могут варьироваться в зависимости от сложности.</i>"
        ),

        "face_detail": (
            "🧖 <b>УХОД ЗА ЛИЦОМ</b>\n\n"
            "🔹 <b>Классические процедуры</b>\n"
            "   Глубокая чистка лица — от €65\n"
            "   Увлажняющий уход — от €75\n"
            "   VALMONT уход за лицом — от €120\n"
            "   mesoestetic уход — от €85\n\n"
            "🔹 <b>Продвинутые процедуры</b>\n"
            "   Химический пилинг — от €60\n"
            "   Микродермабразия — от €70\n"
            "   LED-терапия — от €50\n\n"
            "🔹 <b>Глаза, шея и декольте</b>\n"
            "   Уход за зоной глаз — от €45\n"
            "   Уход за шеей и декольте — от €55\n\n"
            "🔹 <b>Косметология</b>\n"
            "   Перманентный макияж — от €200\n\n"
            "<i>Рекомендуем консультацию для подбора процедуры.</i>"
        ),

        "body_detail": (
            "💆 <b>ТЕЛО И МАССАЖ</b>\n\n"
            "🔹 <b>Массаж</b>\n"
            "   Расслабляющий / Шведский — от €65\n"
            "   Глубокий тканевый массаж — от €75\n"
            "   Ароматерапия — от €75\n"
            "   Массаж спины (30 мин) — от €40\n"
            "   Королевский тайский массаж — от €85\n"
            "   Традиционный тайский массаж — от €85\n"
            "   Широдхара — от €95\n\n"
            "🔹 <b>Уход за телом</b>\n"
            "   Детокс-пилинг Vagheggi (40 мин) — €40\n"
            "   THALION Amazon Пилинг (40 мин) — €50\n"
            "   Жиросжигающее обёртывание (50 мин) — €65\n"
            "   AROSHA обёртывания — от €70\n"
            "   Прессотерапия — от €40\n\n"
            "🔹 <b>СПА-пакеты</b>\n"
            "   ⚡ <b>АКЦИЯ:</b> Антистресс: массаж спины + прессотерапия\n"
            "      <b>€79</b> <s>€115</s> — <b>Экономия 31%!</b>\n"
            "   Peaks of Slimness VALMONT (1ч) — €95\n"
            "   Serene Renaissance — от €120\n"
            "   Lunchbreak Escape — от €80\n"
            "   Revitalizing Getaway — от €150\n\n"
            "<i>Спросите о сезонных СПА-предложениях!</i>"
        ),

        "aesthetics_detail": (
            "✨ <b>ЭСТЕТИЧЕСКИЕ ПРОЦЕДУРЫ</b>\n\n"
            "🔹 <b>Ресницы и брови</b>\n"
            "   Ламинирование ресниц — от €50\n"
            "   Оформление бровей + окрашивание — от €20\n"
            "   Наращивание ресниц — от €80\n\n"
            "🔹 <b>Эпиляция</b>\n"
            "   LYCON воск (разные зоны) — от €10\n"
            "   Полная депиляция — от €80\n\n"
            "🔹 <b>Перманентный макияж</b>\n"
            "   Брови — от €200\n"
            "   Губы — от €200\n\n"
            "<i>Все процедуры выполняются сертифицированными специалистами.</i>"
        ),

        "him_detail": (
            "🧔 <b>ДЛЯ НЕГО</b>\n\n"
            "🔹 Мужская стрижка и укладка — от €30\n"
            "🔹 Стрижка бороды — от €15\n"
            "🔹 Стрижка + борода — от €40\n"
            "🔹 Японский маникюр (мужской) — от €40\n"
            "🔹 Японский педикюр (мужской) — от €45\n"
            "🔹 Глубокий тканевый массаж — от €75\n"
            "🔹 Мужской уход за лицом — от €65\n"
            "🔹 Воск для спины — от €25\n\n"
            "<i>Изысканный уход в утончённой атмосфере.</i>"
        ),

        "prices_title": (
            "💰 <b>Популярные услуги и акции</b>\n\n"
            "⭐ <b>Популярное</b>\n"
            "   💅 Топ Мастер Маникюр — от €45\n"
            "   🦶 Тотальный Педикюр — от €65\n"
            "   ✂️ The Scissor's Edge — от €70\n\n"
            "🔥 <b>Акция</b>\n"
            "   🧘 Антистресс: Массаж спины + Прессотерапия\n"
            "      <b>€79</b> <s>€115</s> — <b>Экономия 31%!</b>\n\n"
            "🎁 <b>Другие предложения</b>\n"
            "   🎫 Абонементы — экономьте на регулярных визитах\n"
            "   🎁 Подарочные сертификаты\n\n"
            "Полный список из 264 услуг — нажмите <b>Записаться</b>."
        ),

        "book_title": (
            "📅 <b>Записаться на приём</b>\n\n"
            "Выберите категорию для бронирования на Fresha\n"
            "или нажмите <b>Все услуги</b>:"
        ),
        "btn_book_all": "📋 Все услуги",
        "btn_book_hair": "💇 Записаться: Волосы",
        "btn_book_nails": "💅 Записаться: Ногти",
        "btn_book_aesthetics": "✨ Записаться: Эстетика",
        "btn_book_category": "📅 Записаться в эту категорию",

        "contact_title": (
            "📞 <b>Контакты MEDLÔFT</b>\n\n"
            f"📞 Телефон: <a href='tel:{PHONE}'>+357 25 380 222</a>\n"
            f"💬 WhatsApp: <a href='{WHATSAPP}'>+357 99 111 331</a>\n"
            f"✈️ Telegram: <a href='{TELEGRAM_CONTACT}'>@Liudmila_Godunova</a>\n"
            f"📸 Instagram: <a href='{INSTAGRAM}'>@medloft_beauty_couture</a>\n"
            f"🌐 Сайт: <a href='{WEBSITE}'>medloft-beauty.com</a>\n"
            f"🛍 Онлайн-бутик: <a href='{BOUTIQUE}'>medloft-boutique.com</a>"
        ),

        "location_title": (
            "📍 <b>Адрес и часы работы</b>\n\n"
            "🏢 <b>MEDLÔFT Beauty Couture</b>\n"
            "Georgiou A' 20, Shop C,D\n"
            "Гермасогея, Лимассол 4047, Кипр\n\n"
            "🕐 <b>Часы работы</b>\n"
            "   Пн – Пт:    9:00 – 19:00\n"
            "   Суббота:    9:00 – 18:00\n"
            "   Воскресенье: Выходной\n\n"
            "Люксовый салон 170 м² на 3 этажах с 7 кабинетами."
        ),
        "btn_map": "🗺 Открыть в Google Maps",
        "btn_send_location": "📍 Отправить геолокацию",

        "team_title": (
            "👩‍🎨 <b>Наша команда</b>\n\n"
            "💇 <b>Светлана</b> — Стилист ⭐ 5.0\n"
            "💇 <b>Елена</b> — Стилист ⭐ 5.0\n"
            "💈 <b>Светлана</b> — Барбер\n"
            "💅 <b>Анна</b> — Мастер маникюра ⭐ 5.0\n"
            "💅 <b>Дория</b> — Мастер маникюра / Эстетист\n"
            "🧖 <b>Диана</b> — Косметолог ⭐ 4.9\n"
            "💆 <b>Катерина</b> — Эстетист / Массажист ⭐ 5.0\n"
            "💆 <b>Мария</b> — Косметолог / Терапевт ⭐ 5.0\n"
            "🏢 <b>Лайма</b> — СПА менеджер / Администратор\n\n"
            "<i>Записывайтесь к любимому мастеру на Fresha.</i>"
        ),
    },
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def get_lang(context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get("lang", "en")


def t(context: ContextTypes.DEFAULT_TYPE, key: str) -> str:
    lang = get_lang(context)
    return T[lang].get(key, T["en"].get(key, key))


def main_menu_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "btn_services"), callback_data="services")],
        [InlineKeyboardButton(t(context, "btn_prices"), callback_data="prices")],
        [InlineKeyboardButton(t(context, "btn_book"), callback_data="book")],
        [InlineKeyboardButton(t(context, "btn_contact"), callback_data="contact")],
        [InlineKeyboardButton(t(context, "btn_location"), callback_data="location")],
        [InlineKeyboardButton(t(context, "btn_team"), callback_data="team")],
        [InlineKeyboardButton(t(context, "btn_lang"), callback_data="toggle_lang")],
    ])


def services_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "cat_hair"), callback_data="svc_hair")],
        [InlineKeyboardButton(t(context, "cat_nails"), callback_data="svc_nails")],
        [InlineKeyboardButton(t(context, "cat_face"), callback_data="svc_face")],
        [InlineKeyboardButton(t(context, "cat_body"), callback_data="svc_body")],
        [InlineKeyboardButton(t(context, "cat_aesthetics"), callback_data="svc_aesthetics")],
        [InlineKeyboardButton(t(context, "cat_him"), callback_data="svc_him")],
        [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
    ])


# Map service categories to their Fresha booking links
SVC_BOOK_LINKS = {
    "svc_hair": FRESHA_HAIR,
    "svc_nails": FRESHA_NAILS,
    "svc_face": FRESHA_AESTHETICS,
    "svc_body": FRESHA_ALL,
    "svc_aesthetics": FRESHA_AESTHETICS,
    "svc_him": FRESHA_ALL,
}

SVC_DETAIL_KEYS = {
    "svc_hair": "hair_detail",
    "svc_nails": "nails_detail",
    "svc_face": "face_detail",
    "svc_body": "body_detail",
    "svc_aesthetics": "aesthetics_detail",
    "svc_him": "him_detail",
}


def service_detail_keyboard(context: ContextTypes.DEFAULT_TYPE, svc: str) -> InlineKeyboardMarkup:
    link = SVC_BOOK_LINKS.get(svc, FRESHA_ALL)
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "btn_book_category"), url=link)],
        [InlineKeyboardButton(t(context, "btn_back_services"), callback_data="services")],
        [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
    ])


def book_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "btn_book_all"), url=FRESHA_ALL)],
        [InlineKeyboardButton(t(context, "btn_book_hair"), url=FRESHA_HAIR)],
        [InlineKeyboardButton(t(context, "btn_book_nails"), url=FRESHA_NAILS)],
        [InlineKeyboardButton(t(context, "btn_book_aesthetics"), url=FRESHA_AESTHETICS)],
        [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
    ])


def location_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "btn_map"), url=GOOGLE_MAPS)],
        [InlineKeyboardButton(t(context, "btn_send_location"), callback_data="send_location")],
        [InlineKeyboardButton(t(context, "btn_book"), callback_data="book")],
        [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
    ])


def back_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(context, "btn_book"), callback_data="book")],
        [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
    ])


# ─── Handlers ─────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    context.user_data.setdefault("lang", "en")
    await update.message.reply_text(
        t(context, "welcome"),
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(context),
        disable_web_page_preview=True,
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle all inline keyboard callbacks."""
    query = update.callback_query
    await query.answer()
    data = query.data

    # Language toggle
    if data == "toggle_lang":
        current = get_lang(context)
        context.user_data["lang"] = "ru" if current == "en" else "en"
        data = "main_menu"

    # Main menu
    if data == "main_menu":
        await query.edit_message_text(
            t(context, "welcome"),
            parse_mode=ParseMode.HTML,
            reply_markup=main_menu_keyboard(context),
            disable_web_page_preview=True,
        )

    # Services overview
    elif data == "services":
        await query.edit_message_text(
            t(context, "services_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=services_keyboard(context),
        )

    # Individual service category
    elif data.startswith("svc_"):
        detail_key = SVC_DETAIL_KEYS.get(data, "hair_detail")
        await query.edit_message_text(
            t(context, detail_key),
            parse_mode=ParseMode.HTML,
            reply_markup=service_detail_keyboard(context, data),
        )

    # Prices
    elif data == "prices":
        await query.edit_message_text(
            t(context, "prices_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(t(context, "btn_book"), callback_data="book")],
                [InlineKeyboardButton(t(context, "btn_back"), callback_data="main_menu")],
            ]),
        )

    # Book
    elif data == "book":
        await query.edit_message_text(
            t(context, "book_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=book_keyboard(context),
        )

    # Contact
    elif data == "contact":
        await query.edit_message_text(
            t(context, "contact_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard(context),
            disable_web_page_preview=True,
        )

    # Location
    elif data == "location":
        await query.edit_message_text(
            t(context, "location_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=location_keyboard(context),
        )

    # Send location pin
    elif data == "send_location":
        await query.message.reply_location(
            latitude=SALON_LAT,
            longitude=SALON_LON,
        )

    # Team
    elif data == "team":
        await query.edit_message_text(
            t(context, "team_title"),
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard(context),
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    lang = get_lang(context)
    if lang == "ru":
        text = (
            "<b>Помощь</b>\n\n"
            "/start — Главное меню\n"
            "/services — Наши услуги\n"
            "/book — Записаться на приём\n"
            "/contact — Контакты\n"
            "/location — Адрес и часы работы\n"
            "/lang — Сменить язык"
        )
    else:
        text = (
            "<b>Help</b>\n\n"
            "/start — Main menu\n"
            "/services — Our services\n"
            "/book — Book an appointment\n"
            "/contact — Contact info\n"
            "/location — Location & hours\n"
            "/lang — Switch language"
        )
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


async def services_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /services command."""
    await update.message.reply_text(
        t(context, "services_title"),
        parse_mode=ParseMode.HTML,
        reply_markup=services_keyboard(context),
    )


async def book_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /book command."""
    await update.message.reply_text(
        t(context, "book_title"),
        parse_mode=ParseMode.HTML,
        reply_markup=book_keyboard(context),
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /contact command."""
    await update.message.reply_text(
        t(context, "contact_title"),
        parse_mode=ParseMode.HTML,
        reply_markup=back_keyboard(context),
        disable_web_page_preview=True,
    )


async def location_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /location command."""
    await update.message.reply_text(
        t(context, "location_title"),
        parse_mode=ParseMode.HTML,
        reply_markup=location_keyboard(context),
    )


async def lang_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /lang command — toggle language."""
    current = get_lang(context)
    context.user_data["lang"] = "ru" if current == "en" else "en"
    await update.message.reply_text(
        t(context, "welcome"),
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu_keyboard(context),
        disable_web_page_preview=True,
    )


async def post_init(app: Application) -> None:
    """Set bot commands for the menu button."""
    await app.bot.set_my_commands([
        BotCommand("start", "Main menu / Главное меню"),
        BotCommand("services", "Our services / Услуги"),
        BotCommand("book", "Book now / Записаться"),
        BotCommand("contact", "Contact / Контакты"),
        BotCommand("location", "Location & Hours / Адрес"),
        BotCommand("lang", "Switch language / Сменить язык"),
        BotCommand("help", "Help / Помощь"),
    ])


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    """Start the bot."""
    if TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("⚠️  Please set your bot token!")
        print("   export MEDLOFT_BOT_TOKEN='your-token-from-botfather'")
        print("   python medloft_bot.py")
        return

    app = Application.builder().token(TOKEN).post_init(post_init).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("services", services_command))
    app.add_handler(CommandHandler("book", book_command))
    app.add_handler(CommandHandler("contact", contact_command))
    app.add_handler(CommandHandler("location", location_command))
    app.add_handler(CommandHandler("lang", lang_command))

    # Callback handler for all inline buttons
    app.add_handler(CallbackQueryHandler(button_handler))

    logger.info("✨ MEDLÔFT Beauty Couture bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
