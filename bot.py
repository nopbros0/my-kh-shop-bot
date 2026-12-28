import html
import logging
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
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

# ជម្រើសសេវាកម្មដឹកជញ្ជូន
DELIVERY_OPTIONS = {
    "ship_pp": "🛵 ដឹកដល់ផ្ទះ (ភ្នំពេញ)",
    "ship_jt": "🚚 J&T Express (ខេត្ត)",
    "ship_vb": "🚌 វីរៈប៊ុនថាំ (Virak Buntham)",
    "ship_cap": "📦 កាពីតូល (Capitol)",
    "ship_pickup": "🏪 មកយកផ្ទាល់នៅហាង",
}

PRODUCTS = {
    "rosy_1": {
        "name": "🌷 Rosy Violet (1 ប្រអប់)",
        "short": "🌷 Rosy Violet x1",
        "price": 15.00,
        "photo": "rosy",
        "badge": "✨ ពេញនិយម",
        "desc": "ក្លិន Rosy Violet ក្រអូបផ្អែមប្រណីត ទន់ភ្លន់ ជាប់ក្លិនបានយូរ 1 ប្រអប់ $15 (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "black_1": {
        "name": "🖤 Black Vanilla (1 ប្រអប់)",
        "short": "🖤 Black Vanilla x1",
        "price": 15.00,
        "photo": "black",
        "badge": "✨ ពេញនិយម",
        "desc": "ក្លិន Black Vanilla ក្រអូបទាក់ទាញ ស៊ិចស៊ី ជាប់បានយូរ 1 ប្រអប់ $15 (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "mix_2": {
        "name": "🔥 ឈុត 2 ប្រអប់ (Rosy + Black)",
        "short": "🔥 ឈុត Mix (2 ប្រអប់)",
        "price": 25.00,
        "photo": "set",
        "badge": "💎 ចំណេញ $5",
        "desc": "ប្រូម៉ូសិនពិសេស! បានទាំង Rosy Violet + Black Vanilla 2 ប្រអប់ត្រឹមតែ $25 (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "rosy_2": {
        "name": "🌷 Rosy Violet (2 ប្រអប់)",
        "short": "🌷 Rosy Violet x2",
        "price": 25.00,
        "photo": "rosy",
        "badge": "💎 ចំណេញ $5",
        "desc": "ប្រូម៉ូសិនពិសេស! ឡេទឹកអប់ស្នេហ៍ Rosy Violet 2 ប្រអប់ត្រឹមតែ $25 (ហ្វ្រីដឹកជញ្ជូន!)",
    },
    "black_2": {
        "name": "🖤 Black Vanilla (2 ប្រអប់)",
        "short": "🖤 Black Vanilla x2",
        "price": 25.00,
        "photo": "black",
        "badge": "💎 ចំណេញ $5",
        "desc": "ប្រូម៉ូសិនពិសេស! ឡេទឹកអប់ស្នេហ៍ Black Vanilla 2 ប្រអប់ត្រឹមតែ $25 (ហ្វ្រីដឹកជញ្ជូន!)",
    },
}

logging.basicConfig(level=logging.INFO)


def cart_summary(cart: dict):
    total_qty = sum(cart.values())
    total_price = sum(PRODUCTS[pid]["price"] * qty for pid, qty in cart.items() if pid in PRODUCTS)
    return total_qty, total_price


def menu_keyboard(cart: dict):
    qty, total = cart_summary(cart)
    keyboard = [
        [
            InlineKeyboardButton("🌷 Rosy (1 ប្រអប់) • $15", callback_data="view_rosy_1"),
            InlineKeyboardButton("🖤 Black (1 ប្រអប់) • $15", callback_data="view_black_1"),
        ],
        [
            InlineKeyboardButton("🔥 ឈុត 2 ប្រអប់ (Rosy + Black) • $25 💎", callback_data="view_mix_2"),
        ],
        [
            InlineKeyboardButton("🌷 Rosy x2 • $25", callback_data="view_rosy_2"),
            InlineKeyboardButton("🖤 Black x2 • $25", callback_data="view_black_2"),
        ],
    ]
    cart_label = f"🛒 កន្ត្រកទិញ ({qty}) • ${total:.0f}" if qty > 0 else "🛒 កន្ត្រកទិញ (ទទេ)"
    keyboard.append([InlineKeyboardButton(cart_label, callback_data="cart")])
    return InlineKeyboardMarkup(keyboard)


def delivery_keyboard():
    keyboard = [
        [InlineKeyboardButton(DELIVERY_OPTIONS["ship_pp"], callback_data="ship_pp")],
        [
            InlineKeyboardButton("🚚 J&T Express", callback_data="ship_jt"),
            InlineKeyboardButton("🚌 វីរៈប៊ុនថាំ", callback_data="ship_vb"),
        ],
        [
            InlineKeyboardButton("📦 កាពីតូល", callback_data="ship_cap"),
            InlineKeyboardButton("🏪 មកយកនៅហាង", callback_data="ship_pickup"),
        ],
        [InlineKeyboardButton("⬅️ ត្រឡប់ទៅទូទាត់វិញ", callback_data="checkout")],
    ]
    return InlineKeyboardMarkup(keyboard)


def menu_text():
    return (
        "✨ <b>ឡេទឹកអប់ស្នេហ៍ (Sneh Perfume Lotion)</b> ✨\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<blockquote>"
        "🎁 <b>តម្លៃពិសេសប្រចាំថ្ងៃ៖</b>\n"
        "• 1 ប្រអប់ ➔ <b>$15</b> (ហ្វ្រីដឹកជញ្ជូន)\n"
        "• 2 ប្រអប់ ➔ <b>$25</b> (ហ្វ្រីដឹក + ចំណេញ $5!)"
        "</blockquote>\n"
        "👇 សូមចុចជ្រើសរើសម៉ូដដែលអ្នកពេញចិត្តខាងក្រោម៖"
    )


async def send_menu(chat_id, context: ContextTypes.DEFAULT_TYPE):
    cart = context.user_data.setdefault("cart", {})
    set_photo = PHOTOS.get("set")
    if set_photo:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=set_photo,
            caption=menu_text(),
            parse_mode="HTML",
            reply_markup=menu_keyboard(cart),
        )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=menu_text(),
            parse_mode="HTML",
            reply_markup=menu_keyboard(cart),
        )


def build_cart_view(cart: dict):
    if not cart:
        text = (
            "🛒 <b>កន្ត្រកទិញរបស់អ្នកនៅទទេ</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "សូមចុចប៊ូតុងខាងក្រោម ដើម្បីជ្រើសរើសឡេទឹកអប់ស្នេហ៍ ✨"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛍️ មើលផលិតផលទាំងអស់", callback_data="menu")]
        ])
        return text, kb

    lines = ["🛒 <b>កន្ត្រកទិញរបស់អ្នក</b>", "━━━━━━━━━━━━━━━━━━", "<blockquote>"]
    keyboard = []
    total = 0.0

    for pid, qty in list(cart.items()):
        item = PRODUCTS[pid]
        subtotal = item["price"] * qty
        total += subtotal
        lines.append(f"• {item['name']} × <b>{qty}</b> = <b>${subtotal:.0f}</b>")
        keyboard.append([
            InlineKeyboardButton("➖", callback_data=f"dec_{pid}"),
            InlineKeyboardButton(f"{item['short']} ({qty})", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data=f"inc_{pid}"),
        ])

    lines.append("</blockquote>")
    lines.append("🚚 ដឹកជញ្ជូន៖ <b>ហ្វ្រី (Free Delivery!)</b>")
    lines.append(f"💰 <b>សរុបត្រូវបង់៖ ${total:.0f}</b>")

    keyboard.append([
        InlineKeyboardButton(f"💳 បន្តទៅបង់ប្រាក់ KHQR (${total:.0f})", callback_data="checkout")
    ])
    keyboard.append([
        InlineKeyboardButton("🛍️ ទិញបន្ថែម", callback_data="menu"),
        InlineKeyboardButton("🗑️ លុបកន្ត្រក", callback_data="clear"),
    ])
    return "\n".join(lines), InlineKeyboardMarkup(keyboard)


async def send_delivery_step(chat_id, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = "awaiting_delivery"
    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            "🚚 <b>ជំហាន 2/3 • ជ្រើសរើសសេវាដឹកជញ្ជូន</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "<blockquote>✅ បានទទួលការបញ្ជាក់ទូទាត់រួចរាល់! អរគុណច្រើន</blockquote>\n"
            "👇 សូមជ្រើសរើសក្រុមហ៊ុនដឹកជញ្ជូនដែលអ្នកចង់បាន៖"
        ),
        parse_mode="HTML",
        reply_markup=delivery_keyboard(),
    )


async def safe_delete(query):
    try:
        await query.delete_message()
    except Exception:
        pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = None
    await send_menu(update.effective_chat.id, context)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    chat_id = update.effective_chat.id
    cart = context.user_data.setdefault("cart", {})

    if data == "noop":
        await query.answer("ប្រើប៊ូតុង ➖ ឬ ➕ ដើម្បីកែចំនួនទំនិញ")
        return

    await query.answer()

    if data == "menu":
        await safe_delete(query)
        await send_menu(chat_id, context)

    elif data.startswith("view_"):
        pid = data.split("_", 1)[1]
        item = PRODUCTS[pid]
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"🛍️ ដាក់ចូលកន្ត្រក • ${item['price']:.0f}", callback_data=f"add_{pid}")],
            [
                InlineKeyboardButton("⬅️ ត្រឡប់ក្រោយ", callback_data="menu"),
                InlineKeyboardButton("🛒 មើលកន្ត្រក", callback_data="cart"),
            ],
        ])
        text = (
            f"<b>{item['name']}</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"🏷️ ប្រូម៉ូសិន៖ <b>{item['badge']}</b>\n"
            f"💵 តម្លៃ៖ <b>${item['price']:.0f}</b> (ហ្វ្រីដឹកជញ្ជូន!)\n"
            f"📝 {item['desc']}"
            f"</blockquote>"
        )
        await safe_delete(query)
        photo_id = PHOTOS.get(item["photo"]) or PHOTOS.get("set")
        if photo_id:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=photo_id,
                caption=text,
                parse_mode="HTML",
                reply_markup=keyboard,
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="HTML",
                reply_markup=keyboard,
            )

    elif data.startswith("add_"):
        pid = data.split("_", 1)[1]
        cart[pid] = cart.get(pid, 0) + 1
        qty, total = cart_summary(cart)
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"🛒 មើលកន្ត្រក & បង់ប្រាក់ (${total:.0f})", callback_data="cart")],
            [InlineKeyboardButton("🛍️ ជ្រើសរើសម៉ូដបន្ថែម", callback_data="menu")],
        ])
        await safe_delete(query)
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"✅ <b>បានដាក់ចូលកន្ត្រករួចរាល់!</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"<blockquote>"
                f"• {PRODUCTS[pid]['name']}\n"
                f"• ទំនិញក្នុងកន្ត្រកសរុប៖ <b>{qty}</b> មុខ (<b>${total:.0f}</b>)"
                f"</blockquote>"
            ),
            parse_mode="HTML",
            reply_markup=keyboard,
        )

    elif data == "cart":
        await safe_delete(query)
        text, kb = build_cart_view(cart)
        await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML", reply_markup=kb)

    elif data.startswith("inc_") or data.startswith("dec_"):
        action, pid = data.split("_", 1)
        if pid in PRODUCTS:
            if action == "inc":
                cart[pid] = cart.get(pid, 0) + 1
            else:
                if cart.get(pid, 0) <= 1:
                    cart.pop(pid, None)
                else:
                    cart[pid] -= 1
        text, kb = build_cart_view(cart)
        await query.edit_message_text(text=text, parse_mode="HTML", reply_markup=kb)

    elif data == "clear":
        cart.clear()
        context.user_data["step"] = None
        await safe_delete(query)
        await context.bot.send_message(
            chat_id=chat_id,
            text="🗑️ <b>បានលុបទំនិញក្នុងកន្ត្រករួចរាល់។</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🛍️ មើលផលិតផលឡើងវិញ", callback_data="menu")]
            ]),
        )

    elif data == "checkout":
        if not cart:
            await safe_delete(query)
            text, kb = build_cart_view(cart)
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML", reply_markup=kb)
            return

        context.user_data["step"] = "awaiting_slip"
        context.user_data.pop("slip_file_id", None)
        context.user_data.pop("delivery", None)
        _, total = cart_summary(cart)
        await safe_delete(query)

        paid_kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ ទូទាត់រួចហើយ ➔ ជ្រើសសេវាដឹក", callback_data="paid_done")],
            [
                InlineKeyboardButton("⬅️ កែកន្ត្រក", callback_data="cart"),
                InlineKeyboardButton("🏠 ម៉ឺនុយដើម", callback_data="menu"),
            ],
        ])
        pay_text = (
            f"💳 <b>ជំហាន 1/3 • ទូទាត់ប្រាក់តាម KHQR</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"💰 ទឹកប្រាក់ត្រូវបង់៖ <b>${total:.0f}</b>\n"
            f"🚚 សេវាដឹកជញ្ជូន៖ <b>ហ្វ្រី (Free!)</b>"
            f"</blockquote>\n"
            f"📸 សូមស្កេន KHQR រួច <b>ផ្ញើរូបវិក្កយបត្របង់ប្រាក់</b> មកកាន់ Bot\n"
            f"<i>(ឬចុចប៊ូតុង ✅ ទូទាត់រួចហើយ ខាងក្រោម)</i>"
        )
        qr_id = PHOTOS.get("qr")
        if qr_id:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=qr_id,
                caption=pay_text,
                parse_mode="HTML",
                reply_markup=paid_kb,
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=pay_text,
                parse_mode="HTML",
                reply_markup=paid_kb,
            )

    elif data == "paid_done":
        if not cart:
            await safe_delete(query)
            text, kb = build_cart_view(cart)
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML", reply_markup=kb)
            return
        await safe_delete(query)
        await send_delivery_step(chat_id, context)

    elif data in DELIVERY_OPTIONS:
        delivery_name = DELIVERY_OPTIONS[data]
        context.user_data["delivery"] = delivery_name
        context.user_data["step"] = "awaiting_location"
        await safe_delete(query)
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"📍 <b>ជំហាន 3/3 • បំពេញទីតាំងដឹកជញ្ជូន</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"<blockquote>🚚 សេវាកម្មដឹកជញ្ជូន៖ <b>{delivery_name}</b></blockquote>\n"
                f"✍️ សូមផ្ញើ <b>ឈ្មោះ + លេខទូរស័ព្ទ + អាសយដ្ឋាន</b> មកកាន់ Bot ឥឡូវនេះ!"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ ប្តូរសេវាកម្មដឹកជញ្ជូន", callback_data="paid_done")]
            ]),
        )


async def handle_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id
    caption = (update.message.caption or "").strip().lower()

    # Admin ផ្ញើរូបភាពផលិតផល / KHQR ដោយដាក់ caption: set_rosy / set_black / set_set / set_qr
    if user.id == ADMIN_CHAT_ID and update.message.photo and caption in ("set_rosy", "set_black", "set_set", "set_qr"):
        key = caption.replace("set_", "")
        file_id = update.message.photo[-1].file_id
        PHOTOS[key] = file_id
        env_name = f"PHOTO_{key.upper()}"
        await update.message.reply_text(
            f"✅ បានកំណត់រូបភាព <b>{key}</b> រួចរាល់!\n\n"
            f"📌 ដើម្បីឱ្យរូបភាពជាប់រហូត សូមដាក់ក្នុង Railway (<code>Variables</code> → <code>+ New</code>):\n"
            f"• ឈ្មោះ៖ <code>{env_name}</code>\n"
            f"• តម្លៃ៖ <code>{file_id}</code>",
            parse_mode="HTML",
        )
        return

    step = context.user_data.get("step")
    cart = context.user_data.get("cart", {})

    # ជំហាន ១៖ ភ្ញៀវផ្ញើរូបវិក្កយបត្របង់ប្រាក់
    if step == "awaiting_slip":
        if update.message.photo:
            context.user_data["slip_file_id"] = update.message.photo[-1].file_id
            await send_delivery_step(chat_id, context)
        else:
            await update.message.reply_text(
                "📸 សូមផ្ញើ <b>រូបវិក្កយបត្របង់ប្រាក់</b> ឬចុចប៊ូតុង <b>✅ ទូទាត់រួចហើយ</b> ខាងលើ!",
                parse_mode="HTML",
            )
        return

    # ជំហាន ២៖ ភ្ញៀវបំពេញទីតាំង និងលេខទូរស័ព្ទ
    if step == "awaiting_location" and cart:
        lines, total = [], 0.0
        for pid, qty in cart.items():
            item = PRODUCTS[pid]
            subtotal = item["price"] * qty
            total += subtotal
            lines.append(f"• {item['name']} × {qty} = ${subtotal:.0f}")

        delivery_name = context.user_data.get("delivery", "មិនបានជ្រើស")
        slip_file_id = context.user_data.get("slip_file_id")
        customer_text = html.escape(update.message.caption or update.message.text or "(គ្មានអត្ថបទ)")
        safe_name = html.escape(user.full_name or "គ្មានឈ្មោះ")
        safe_username = f"@{html.escape(user.username)}" if user.username else "គ្មាន"

        admin_msg = (
            f"🔔 <b>មានការកុម្ម៉ង់ថ្មី — ឡេទឹកអប់ស្នេហ៍!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👤 អតិថិជន៖ <b>{safe_name}</b> ({safe_username})\n"
            f"<blockquote>" + "\n".join(lines) + "</blockquote>\n"
            f"🚚 សេវាដឹក៖ <b>{html.escape(delivery_name)}</b> (ហ្វ្រី!)\n"
            f"💰 សរុប៖ <b>${total:.0f}</b>\n"
            f"📍 ទីតាំង &amp; លេខទូរស័ព្ទ៖\n<code>{customer_text}</code>"
        )

        if slip_file_id:
            await context.bot.send_photo(
                chat_id=ADMIN_CHAT_ID,
                photo=slip_file_id,
                caption=admin_msg,
                parse_mode="HTML",
            )
        else:
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=admin_msg,
                parse_mode="HTML",
            )

        cart.clear()
        context.user_data["step"] = None
        context.user_data.pop("slip_file_id", None)
        context.user_data.pop("delivery", None)

        await update.message.reply_text(
            f"🎉 <b>អរគុណសម្រាប់ការកុម្ម៉ង់!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"ក្រុមការងារយើងបានទទួលការកុម្ម៉ង់របស់អ្នកហើយ នឹងពិនិត្យវិក្កយបត្រ រួចរៀបចំដឹកជូនតាម <b>{html.escape(delivery_name)}</b> ឆាប់ៗនេះ ✨"
            f"</blockquote>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🛍️ កុម្ម៉ង់បន្ថែមទៀត", callback_data="menu")]
            ]),
        )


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
