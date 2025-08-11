import requests
import json
import random

# ——— تنظیمات ———
TOKEN = "8285737625:AAEtF2tN5R3maiZsTVdANDjoraeIt3WDSbo"
ADMIN_CHAT_ID = 1883496290
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"

# ——— محصولات فروشگاه ———
products = {
    "👕 پسرانه": [
        {
            "id": 1,
            "name": "شلوار جین پسرانه",
            "price": 290000,
            "image": "https://i.imgur.com/BoyJeans.jpg"
        },
        {
            "id": 2,
            "name": "تیشرت کارتونی",
            "price": 150000,
            "image": "https://i.imgur.com/BoyTshirt.jpg"
        }
    ],
    "👗 دخترانه": [
        {
            "id": 3,
            "name": "لباس مجلسی دخترانه",
            "price": 450000,
            "image": "https://i.imgur.com/GirlDress.jpg"
        },
        {
            "id": 4,
            "name": "ست شلوارک و تیشرت",
            "price": 180000,
            "image": "https://i.imgur.com/GirlSet.jpg"
        }
    ],
    "👶 نوزاد": [
        {
            "id": 5,
            "name": "ست نوزادی پشمی",
            "price": 320000,
            "image": "https://i.imgur.com/BabyWool.jpg"
        }
    ]
}

# ——— سبد خرید ———
user_cart = {}  # {chat_id: [{"id": 1, "qty": 2}, ...]}
user_data = {}  # {chat_id: {"phone": "...", "address": "..."}}

# ——— ارسال پیام ———
def send_message(chat_id, text, reply_markup=None, parse_mode="Markdown"):
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(f"{BASE_URL}/sendMessage", data=data)
    except:
        pass

# ——— ارسال عکس ———
def send_photo(chat_id, photo, caption, reply_markup=None):
    data = {
        "chat_id": chat_id,
        "photo": photo,
        "caption": caption,
        "parse_mode": "Markdown"
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(f"{BASE_URL}/sendPhoto", data=data)
    except:
        pass

# ——— دریافت آپدیت‌ها ———
def get_updates(offset=None):
    url = f"{BASE_URL}/getUpdates"
    params = {"timeout": 30, "offset": offset}
    try:
        response = requests.get(url, params=params)
        return response.json().get("result", [])
    except:
        return []

# ——— منوی اصلی ———
def main_menu():
    return {
        "keyboard": [
            ["🛍 محصولات"],
            ["🛒 سبد خرید"],
            ["📞 تماس با ما"],
            ["🔍 پیگیری سفارش"]
        ],
        "resize_keyboard": True
    }

# ——— منوی دسته‌بندی‌ها ———
def categories_menu():
    buttons = []
    for category in products.keys():
        buttons.append([{"text": category, "callback_data": f"cat_{category}"}])
    buttons.append([{"text": "🔙 بازگشت", "callback_data": "start"}])
    return {"inline_keyboard": buttons}

# ——— منوی سبد خرید ———
def cart_menu(chat_id):
    cart = user_cart.get(chat_id, [])
    if not cart:
        return None
    buttons = [
        [{"text": "💳 ثبت سفارش", "callback_data": "checkout"}],
        [{"text": "🗑 پاک کردن سبد", "callback_data": "clear_cart"}],
        [{"text": "🔙 بازگشت", "callback_data": "start"}]
    ]
    return {"inline_keyboard": buttons}

# ——— شروع ———
def start(chat_id):
    user_cart[chat_id] = user_cart.get(chat_id, [])
    send_message(
        chat_id,
        "🌟 به *فروشگاه ایابس باچا* خوش آمدید!\n"
        "لطفاً یکی از گزینه‌ها را انتخاب کنید:",
        reply_markup=main_menu()
    )

# ——— پردازش دکمه‌ها ———
def handle_callback(query):
    chat_id = query["message"]["chat"]["id"]
    data = query["data"]
    message_id = query["message"]["message_id"]

    if data == "start":
        edit_message(chat_id, message_id, "منوی اصلی:", reply_markup=main_menu())
    elif data == "cart":
        cart = user_cart.get(chat_id, [])
        if not cart:
            send_message(chat_id, "سبد خرید شما خالی است.", reply_markup=main_menu())
            return
        text = "🛒 *سبد خرید شما:*\n\n"
        total = 0
        for item in cart:
            prod = None
            for cat in products.values():
                prod = next((p for p in cat if p["id"] == item["id"]), None)
                if prod: break
            if prod:
                line_total = prod["price"] * item["qty"]
                total += line_total
                text += f"📦 {prod['name']}\n🔢 تعداد: {item['qty']} × {prod['price']:,} = {line_total:,} تومان\n\n"
        text += f"*مبلغ کل: {total:,} تومان*"
        edit_message(chat_id, message_id, text, reply_markup=cart_menu(chat_id))
    elif data.startswith("cat_"):
        category = data.split("cat_", 1)[1]
        edit_message(chat_id, message_id, f"محصولات دسته *{category}*:", parse_mode="Markdown")
        for prod in products[category]:
            keyboard = {"inline_keyboard": [[{"text": "➕ اضافه به سبد", "callback_data": f"add_{prod['id']}"}]]}
            send_photo(
                chat_id,
                prod["image"],
                f"🛍 *{prod['name']}*\n💰 قیمت: {prod['price']:,} تومان",
                reply_markup=keyboard
            )
        back_button = {"inline_keyboard": [[{"text": "🔙 بازگشت", "callback_data": "start"}]]}
        send_message(chat_id, "بازگشت:", reply_markup=back_button)
    elif data.startswith("add_"):
        prod_id = int(data.split("add_", 1)[1])
        if chat_id not in user_cart:
            user_cart[chat_id] = []
        item = next((p for p in user_cart[chat_id] if p["id"] == prod_id), None)
        if item:
            item["qty"] += 1
        else:
            user_cart[chat_id].append({"id": prod_id, "qty": 1})
        answer_callback(query["id"], "✅ محصول به سبد خرید اضافه شد!")
    elif data == "clear_cart":
        user_cart[chat_id] = []
        edit_message(chat_id, message_id, "سبد خرید شما خالی شد.", reply_markup=main_menu())
    elif data == "checkout":
        send_message(chat_id, "لطفاً آدرس کامل خود را وارد کنید:")
        user_data[chat_id] = {"awaiting": "address"}
    elif data == "contact":
        edit_message(chat_id, message_id,
            "📞 *تماس با ما*\n"
            "آیدی: @admin_koodak\n"
            "تلفن: 09123456789\n"
            "آدرس: تهران، خیابان پاسداران",
            parse_mode="Markdown"
        )
        back_button = {"inline_keyboard": [[{"text": "🔙 بازگشت", "callback_data": "start"}]]}
        send_message(chat_id, "بازگشت:", reply_markup=back_button)
    elif data == "track":
        send_message(chat_id, "لطفاً شناسه سفارش خود را وارد کنید (مثلاً: ORD-1234):")
        user_data[chat_id] = {"awaiting": "track"}

# ——— ویرایش پیام ———
def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="Markdown"):
    data = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": parse_mode
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(f"{BASE_URL}/editMessageText", data=data)
    except:
        pass

# ——— پاسخ به کالبک ———
def answer_callback(callback_id, text=""):
    requests.post(f"{BASE_URL}/answerCallbackQuery", data={"callback_query_id": callback_id, "text": text})

# ——— پردازش پیام‌های متنی ———
def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if chat_id not in user_data:
        user_data[chat_id] = {}

    awaiting = user_data[chat_id].get("awaiting")

    if awaiting == "address":
        user_data[chat_id]["address"] = text
        send_message(chat_id, "لطفاً شماره تماس خود را وارد کنید (مثلاً 09123456789):")
        user_data[chat_id]["awaiting"] = "phone"
    elif awaiting == "phone":
        phone = text.strip()
        if not phone.startswith("09") or len(phone) != 11:
            send_message(chat_id, "❌ لطفاً یک شماره معتبر وارد کنید (مثلاً 09123456789):")
            return
        user_data[chat_id]["phone"] = phone
        finalize_order(chat_id)
    elif awaiting == "track":
        order_id = text.upper()
        status = f"🔹 سفارش `{order_id}`\n📦 وضعیت: در حال آماده‌سازی 🚚"
        send_message(chat_id, status, parse_mode="Markdown")
        send_message(chat_id, "منوی اصلی:", reply_markup=main_menu())
        user_data[chat_id]["awaiting"] = None

# ——— ثبت نهایی سفارش ———
def finalize_order(chat_id):
    cart = user_cart.get(chat_id, [])
    if not cart:
        send_message(chat_id, "سبد خرید شما خالی است!")
        return
    address = user_data[chat_id]["address"]
    phone = user_data[chat_id]["phone"]
    total_price = 0
    order_details = "📋 *سفارش جدید!*\n"
    for item in cart:
        prod = None
        for cat in products.values():
            prod = next((p for p in cat if p["id"] == item["id"]), None)
            if prod: break
        if prod:
            line_total = prod["price"] * item["qty"]
            total_price += line_total
            order_details += f"🛍 {prod['name']} × {item['qty']} = {line_total:,} تومان\n"
    order_details += f"\n💰 مجموع: {total_price:,} تومان\n📞 تماس: {phone}\n🏠 آدرس: {address}"
    
    # ارسال به ادمین
    send_message(ADMIN_CHAT_ID, order_details, parse_mode="Markdown")
    
    # ایجاد شناسه سفارش
    order_id = f"ORD-{random.randint(10000, 99999)}"
    send_message(chat_id, f"✅ سفارش شما با موفقیت ثبت شد!\n🔹 شناسه سفارش: `{order_id}`", parse_mode="Markdown")
    send_message(chat_id, "ممنون از خرید شما! 🌟", reply_markup=main_menu())
    
    # پاک کردن
    user_data[chat_id]["awaiting"] = None
    user_cart[chat_id] = []

# ——— شروع ربات ———
if __name__ == '__main__':
    print("ربات شروع به کار کرد...")
    offset = None
    while True:
        updates = get_updates(offset)
        for update in updates:
            offset = update["update_id"] + 1
            if "message" in update:
                message = update["message"]
                chat_id = message["chat"]["id"]
                text = message.get("text", "")
                if text == "/start":
                    start(chat_id)
                elif text == "🛍 محصولات":
                    send_message(chat_id, "دسته‌بندی‌ها:", reply_markup=categories_menu())
                elif text == "🛒 سبد خرید":
                    send_message(chat_id, "در حال بارگذاری سبد خرید...", reply_markup=None)
                    send_message(chat_id, "سبد خرید:", reply_markup=cart_menu(chat_id))
                elif text == "📞 تماس با ما":
                    send_message(chat_id, "در حال نمایش اطلاعات تماس...", reply_markup=None)
                    send_message(chat_id, "📞 تماس با ما", reply_markup=main_menu())
                elif text == "🔍 پیگیری سفارش":
                    send_message(chat_id, "لطفاً شناسه سفارش خود را وارد کنید (مثلاً: ORD-1234):")
                    user_data[chat_id] = {"awaiting": "track"}
            elif "callback_query" in update:
                handle_callback(update["callback_query"])
            elif "edited_message" in update:
                pass
