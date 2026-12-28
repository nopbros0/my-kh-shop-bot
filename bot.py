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

PRODUCTS = {
    "p1": {"name": "កាហ្វេពិសេស", "price": 2.50, "desc": "កាហ្វេរសជាតិដើម ឈ្ងុយឆ្ងាញ់"},
    "p2": {"name": "អាវយឺត", "price": 10.00, "desc": "សាច់ក្រណាត់កប្បាស ទំហំ M, L, XL"},
    "p3": {"name": "កាសឥតខ្សែ", "price": 18.00, "desc": "សំឡេងច្បាស់ កាន់ថ្មយូរ"},
}

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🛍️ មើលផលិតផល", callback_data="menu")],
        [InlineKeyboardButton("🛒 កន្ត្រកទិញរបស់ខ្ញុំ", callback_data="cart")],
    ]
    await update.message.reply_text(
        "សូមស្វាគមន៍មកកាន់ MyShop! សូមជ្រើសរើសម៉ឺនុយខាងក្រោម៖",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def show_menu(query):
    keyboard = [
        [InlineKeyboardButton(f"{item['name']} - ${item['price']:.2f}", callback_data=f"view_{pid}")]
        for pid, item in PRODUCTS.items()
    ]
    keyboard.append([InlineKeyboardButton("🛒 មើលកន្ត្រកទិញ", callback_data="cart")])
    await query.edit_message_text(
        "📦 **បញ្ជីផលិតផល៖**\nសូមចុចលើផលិតផលដើម្បីមើលព័ត៌មានលម្អិត៖",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    cart = context.user_data.setdefault("cart", {})

    if data == "menu":
        await show_menu(query)

    elif data.startswith("view_"):
        pid = data.split("_", 1)[1]
        item = PRODUCTS[pid]
        keyboard = [
            [InlineKeyboardButton("➕ ដាក់ចូលកន្ត្រក", callback_data=f"add_{pid}")],
            [InlineKeyboardButton("⬅️ ត្រឡប់ក្រោយ", callback_data="menu")],
        ]
        await query.edit_message_text(
            f"**{item['name']}**\n💵 តម្លៃ៖ ${item['price']:.2f}\n📝 ព័ត៌មាន៖ {item['desc']}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif data.startswith("add_"):
        pid = data.split("_", 1)[1]
        cart[pid] = cart.get(pid, 0) + 1
        keyboard = [
            [InlineKeyboardButton("🛒 មើលកន្ត្រក និងទូទាត់", callback_data="cart")],
            [InlineKeyboardButton("🛍️ ទិញបន្ថែម", callback_data="menu")],
        ]
        await query.edit_message_text(
            f"✅ បានដាក់ **{PRODUCTS[pid]['name']}** ចូលកន្ត្រករួចរាល់!",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif data == "cart":
        if not cart:
            await query.edit_message_text(
                "🛒 កន្ត្រកទិញរបស់អ្នកទទេ។",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛍️ មើលផលិតផល", callback_data="menu")]]),
            )
            return
        lines = ["🛒 **កន្ត្រកទិញរបស់អ្នក៖**\n"]
        total = 0.0
        for pid, qty in cart.items():
            item = PRODUCTS[pid]
            subtotal = item["price"] * qty
            total += subtotal
            lines.append(f"• {item['name']} x{qty} = ${subtotal:.2f}")
        lines.append(f"\n💰 **សរុប៖ ${total:.2f}**")
        keyboard = [
            [InlineKeyboardButton("✅ បញ្ជាក់ការកុម្ម៉ង់", callback_data="checkout")],
            [InlineKeyboardButton("🗑️ លុបកន្ត្រក", callback_data="clear")],
            [InlineKeyboardButton("⬅️ ទិញបន្ថែម", callback_data="menu")],
        ]
        await query.edit_message_text("\n".join(lines), parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "clear":
        cart.clear()
        await query.edit_message_text(
            "🗑️ បានលុបទំនិញក្នុងកន្ត្រករួចរាល់។",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛍️ មើលផលិតផល", callback_data="menu")]]),
        )

    elif data == "checkout":
        context.user_data["awaiting_info"] = True
        await query.edit_message_text(
            "សូមផ្ញើ **ឈ្មោះ លេខទូរស័ព្ទ និងទីតាំងដឹកជញ្ជូន** មកកាន់ Bot ដើម្បីបញ្ចប់ការកុម្ម៉ង់។\n"
            "(អ្នកក៏អាចផ្ញើរូបវិក្កយបត្របង់ប្រាក់ KHQR ភ្ជាប់មកជាមួយបានដែរ)"
        )


async def handle_order_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        lines.append(f"• {item['name']} x{qty} = ${subtotal:.2f}")

    user = update.effective_user
    customer_text = update.message.caption or update.message.text or "(គ្មានអត្ថបទ)"
    admin_msg = (
        f"🆕 **មានការកុម្ម៉ង់ថ្មី!**\n"
        f"👤 អតិថិជន៖ {user.full_name} (@{user.username or 'គ្មាន'})\n"
        f"📦 ទំនិញ៖\n" + "\n".join(lines) + "\n"
        f"💰 សរុប៖ ${total:.2f}\n"
        f"📍 ព័ត៌មានភ្ញៀវ៖ {customer_text}"
    )

    if update.message.photo:
        await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=update.message.photo[-1].file_id, caption=admin_msg, parse_mode="Markdown")
    else:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_msg, parse_mode="Markdown")

    cart.clear()
    context.user_data["awaiting_info"] = False
    await update.message.reply_text("🎉 អរគុណសម្រាប់ការកុម្ម៉ង់! ក្រុមការងារយើងនឹងទាក់ទងទៅអ្នកវិញឆាប់ៗនេះ។")


def main():
    if not BOT_TOKEN:
        raise ValueError("សូមកំណត់ BOT_TOKEN នៅក្នុង Environment Variables!")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO) & ~filters.COMMAND, handle_order_info))
    app.run_polling()


if __name__ == "__main__":
    main()
