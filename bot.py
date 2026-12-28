import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "1170429001"))

# រូបភាពផលិតផល & KHQR (ផ្ញើរូប + caption: set_rosy / set_black / set_set / set_qr)
PHOTOS = {
    "rosy": os.environ.get("PHOTO_ROSY", ""),
    "black": os.environ.get("PHOTO_BLACK", ""),
    "set": os.environ.get("PHOTO_SET", ""),
    "qr": os.environ.get("PHOTO_QR", ""),
}

PRODUCTS = {
    "rosy_1": {
        "name": "🌸 Rosy Violet (1 ប្រអប់)",
        "price": 15.00,
        "photo": "rosy",
        "desc": "ឡេទឹកអប់ស្នេហ៍ ក្លិន Rosy Violet ក្រអូបផ្អែមប្រណីត 1 ប្រអប់ 15$ (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "black_1": {
        "name": "🖤 Black Vanilla (1 ប្រអប់)",
        "price": 15.00,
        "photo": "black",
        "desc": "ឡេទឹកអប់ស្នេហ៍ ក្លិន Black Vanilla ក្រអូបទាក់ទាញ ជាប់បានយូរ 1 ប្រអប់ 15$ (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "mix_2": {
        "name": "🔥 ឈុត 2 ប្រអប់ (Rosy + Black)",
        "price": 25.00,
        "photo": "set",
        "desc": "ប្រូម៉ូសិនពិសេស! បានទាំង Rosy Violet + Black Vanilla 2 ប្រអប់ត្រឹមតែ 25$ (ហ្វ្រីដឹកជញ្ជូន ចំណេញ 5$!)",
    },
    "rosy_2": {
        "name": "🌸 Rosy Violet (2 ប្រអប់)",
        "price": 25.00,
        "photo": "rosy",
        "desc": "ប្រូម៉ូសិនពិសេស! ឡេទឹកអប់ស្នេហ៍ Rosy Violet 2 ប្រអប់ត្រឹមតែ 25$ (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "black_2": {
        "name": "🖤 Black Vanilla (2 ប្រអប់)",
        "price": 25.00,
        "photo": "black",
        "desc": "ប្រូម៉ូសិនពិសេស! ឡេទឹកអប់ស្នេហ៍ Black Vanilla 2 ប្រអប់ត្រឹមតែ 25$ (ហ្វ្រីដឹកជញ្ជូន!)",
    },
}

logging.basicConfig(level=logging.INFO)


def menu_keyboard():
    keyboard = [
        [InlineKeyboardButton(f"{item['name']} - ${item['price']:.0f} (ហ្វ្រីដឹក)", callback_data=f"view_{pid}")]
        for pid, item in PRODUCTS.items()
    ]
    keyboard.append([InlineKeyboardButton("🛒 មើលកន្ត្រកទិញ", callback_data="cart")])
    return InlineKeyboardMarkup(keyboard)


def menu_text():
    return (
        "✨ **ឡេទឹកអប់ស្នេហ៍ (Sneh Perfume Lotion)** ✨\n"
        "• 1 ប្រអប់ = **$15** (ហ្វ្រីដឹក)\n"
        "• 2 ប្រអប់ = **$25** (ហ្វ្រីដឹក ចំណេញ $5!)\n\n"
        "សូមជ្រើសរើសម៉ូដខាងក្រោម៖"
    )


async def send_menu(chat_id, context: ContextTypes.DEFAULT_TYPE):
    set_photo = PHOTOS.get("set")
    if set_photo:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=set_photo,
            caption=menu_text(),
            parse_mode="Markdown",
            reply_markup=menu_keyboard(),
        )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=menu_text(),
            parse_mode="Markdown",
            reply_markup=menu_keyboard(),
        )


async def safe_delete(query):
    try:
        await query.delete_message()
    except Exception:
        pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_menu(update.effective_chat.id, context)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = update.effective_chat.id
    cart = context.user_data.setdefault("cart", {})

    if data == "menu":
        await safe_delete(query)
        await send_menu(chat_id, context)

    elif data.startswith("view_"):
        pid = data.split("_", 1)[1]
        item = PRODUCTS[pid]
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ ដាក់ចូលកន្ត្រក / កុម្ម៉ង់", callback_data=f"add_{pid}")],
            [InlineKeyboardButton("⬅️ ត្រឡប់ក្រោយ", callback_data="menu")],
        ])
        text = (
            f"**{item['name']}**\n"
            f"💵 តម្លៃ៖ **${item['price']:.0f}** (ហ្វ្រីដឹកជញ្ជូន!)\n"
            f"📝 {item['desc']}"
        )
        await safe_delete(query)
        photo_id = PHOTOS.get(item["photo"]) or PHOTOS.get("set")
        if photo_id:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=photo_id,
                caption=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
            )

    elif data.startswith("add_"):
        pid = data.split("_", 1)[1]
        cart[pid] = cart.get(pid, 0) + 1
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 មើលកន្ត្រក និងបញ្ជាក់ការកុម្ម៉ង់", callback_data="cart")],
            [InlineKeyboardButton("🛍️ ជ្រើសរើសបន្ថែម", callback_data="menu")],
        ])
        await safe_delete(query)
        await context.bot.send_message(
            chat_id=chat_id,
            text=f"✅ បានដាក់ **{PRODUCTS[pid]['name']}** ចូលកន្ត្រករួចរាល់!",
            parse_mode="Markdown",
            reply_markup=keyboard,
        )

    elif data == "cart":
        await safe_delete(query)
        if not cart:
            await context.bot.send_message(
                chat_id=chat_id,
                text="🛒 កន្ត្រកទិញរបស់អ្នកទទេ។",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛍️ មើលផលិតផល", callback_data="menu")]]),
            )
            return
        lines = ["🛒 **កន្ត្រកទិញរបស់អ្នក៖**\n"]
        total = 0.0
        for pid, qty in cart.items():
            item = PRODUCTS[pid]
            subtotal = item["price"] * qty
            total += subtotal
            lines.append(f"• {item['name']} x{qty} = ${subtotal:.0f}")
        lines.append(f"\n🚚 ដឹកជញ្ជូន៖ **ហ្វ្រី (Free!)**")
        lines.append(f"💰 **សរុប៖ ${total:.0f}**")
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ បញ្ជាក់ការកុម្ម៉ង់ & បង់ KHQR", callback_data="checkout")],
            [InlineKeyboardButton("🗑️ លុបកន្ត្រក", callback_data="clear")],
            [InlineKeyboardButton("⬅️ មើលផលិតផលបន្ថែម", callback_data="menu")],
        ])
        await context.bot.send_message(chat_id=chat_id, text="\n".join(lines), parse_mode="Markdown", reply_markup=keyboard)

    elif data == "clear":
        cart.clear()
        await safe_delete(query)
        await context.bot.send_message(
            chat_id=chat_id,
            text="🗑️ បានលុបទំនិញក្នុងកន្ត្រករួចរាល់។",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛍️ មើលផលិតផល", callback_data="menu")]]),
        )

    elif data == "checkout":
        context.user_data["awaiting_info"] = True
        total = sum(PRODUCTS[pid]["price"] * qty for pid, qty in cart.items())
        await safe_delete(query)
        pay_text = (
            f"💳 **ទូទាត់ប្រាក់តាម KHQR**\n"
            f"💰 ចំនួនទឹកប្រាក់ត្រូវបង់៖ **${total:.0f}** (ហ្វ្រីដឹកជញ្ជូន!)\n\n"
            f"សូមស្កេន KHQR ខាងលើ រួចផ្ញើ៖\n"
            f"1️⃣ **រូបវិក្កយបត្របង់ប្រាក់**\n"
            f"2️⃣ **ឈ្មោះ លេខទូរស័ព្ទ និងទីតាំងដឹកជញ្ជូន** មកកាន់ Bot!"
        )
        qr_id = PHOTOS.get("qr")
        if qr_id:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=qr_id,
                caption=pay_text,
                parse_mode="Markdown",
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=(
                    f"💰 ចំនួនទឹកប្រាក់ត្រូវបង់៖ **${total:.0f}** (ហ្វ្រីដឹកជញ្ជូន!)\n\n"
                    f"សូមផ្ញើ **ឈ្មោះ លេខទូរស័ព្ទ និងទីតាំងដឹកជញ្ជូន** (ព្រមទាំងរូបវិក្កយបត្រ KHQR) មកកាន់ Bot!"
                ),
                parse_mode="Markdown",
            )


async def handle_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    caption = (update.message.caption or "").strip().lower()

    # Admin ផ្ញើរូបភាពផលិតផល / KHQR ដោយដាក់ caption: set_rosy / set_black / set_set / set_qr
    if user.id == ADMIN_CHAT_ID and update.message.photo and caption in ("set_rosy", "set_black", "set_set", "set_qr"):
        key = caption.replace("set_", "")
        file_id = update.message.photo[-1].file_id
        PHOTOS[key] = file_id
        env_name = f"PHOTO_{key.upper()}"
        await update.message.reply_text(
            f"✅ បានកំណត់រូបភាព **{key}** រួចរាល់!\n\n"
            f"📌 ដើម្បីឱ្យរូបភាពជាប់រហូត សូមដាក់បន្ទាត់នេះក្នុង Railway (`Variables` → `+ New`):\n"
            f"ឈ្មោះ៖ `{env_name}`\n"
            f"តម្លៃ៖ `{file_id}`",
            parse_mode="Markdown",
        )
        return

    if not context.user_data.get("awaiting_info"):
        return

    cart = context.user_data.get("cart", {})
    if not cart:
        return

    lines, total = [], 0.0
    for pid, qty in cart.items():
        item = PRODUCTS[pid]
        subtotal = item["price"] * qty
        total += subtotal
        lines.append(f"• {item['name']} x{qty} = ${subtotal:.0f}")

    customer_text = update.message.caption or update.message.text or "(គ្មានអត្ថបទ)"
    admin_msg = (
        f"🆕 **មានការកុម្ម៉ង់ថ្មី — ឡេទឹកអប់ស្នេហ៍!**\n"
        f"👤 អតិថិជន៖ {user.full_name} (@{user.username or 'គ្មាន'})\n"
        f"📦 ទំនិញ៖\n" + "\n".join(lines) + "\n"
        f"🚚 ដឹកជញ្ជូន៖ ហ្វ្រី\n"
        f"💰 សរុប៖ ${total:.0f}\n"
        f"📍 ព័ត៌មានភ្ញៀវ៖ {customer_text}"
    )

    if update.message.photo:
        await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=update.message.photo[-1].file_id, caption=admin_msg, parse_mode="Markdown")
    else:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_msg, parse_mode="Markdown")

    cart.clear()
    context.user_data["awaiting_info"] = False
    await update.message.reply_text("🎉 អរគុណសម្រាប់ការកុម្ម៉ង់! ក្រុមការងារយើងនឹងពិនិត្យវិក្កយបត្រ និងទាក់ទងទៅអ្នកវិញឆាប់ៗនេះ។")


def main():
    if not BOT_TOKEN:
        raise ValueError("សូមកំណត់ BOT_TOKEN នៅក្នុង Environment Variables!")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO) & ~filters.COMMAND, handle_messages))
    app.run_polling()


if __name__ == "__main__":
    main()
