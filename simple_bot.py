import requests
import json

# ——— تنظیمات ———
TOKEN = "8285737625:AAEtF2tN5R3maiZsTVdANDjoraeIt3WDSbo"
ADMIN_CHAT_ID = 1883496290
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"

# ——— ارسال پیام ———
def send_message(chat_id, text, reply_markup=None):
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(f"{BASE_URL}/sendMessage", data=data)
    except:
        pass  # اگر ارتباط قطع شد، فقط ادامه بده

# ——— دریافت پیام‌ها ———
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

# ——— منوی محصولات ———
def products_menu():
    return {
        "inline_keyboard": [
            [{"text": "👕 پسرانه", "callback_data": "boys"}],
            [{"text": "👗 دخترانه", "callback_data": "girls"}],
            [{"text": "👶 نوزاد", "callback_data": "baby"}],
            [{"text": "🔙 بازگشت", "callback_data": "start"}]
        ]
    }

# ——— پردازش پیام‌ها ———
def handle_updates():
    offset = None
    print("ربات شروع به کار کرد...")

    while True:
        updates = get_updates(offset)
        for update in updates:
            offset = update["update_id"] + 1

            # پیام معمولی
            if "message" in update:
                message = update["message"]
                chat_id = message["chat"]["id"]
                text = message.get("text", "")

                if text == "/start":
                    send_message(chat_id, "🌟 به فروشگاه *کودک‌مد* خوش آمدید!\nلطفاً یکی از گزینه‌ها را انتخاب کنید:", reply_markup=main_menu())

                elif text == "🛍 محصولات":
                    send_message(chat_id, "دسته‌بندی محصولات:", reply_markup=products_menu())

                elif text == "🛒 سبد خرید":
                    send_message(chat_id, "سبد خرید شما خالی است.")

                elif text == "📞 تماس با ما":
                    send_message(chat_id, "📞 *تماس با ما*\nآیدی: @admin_koodak\nتلفن: 09123456789", reply_markup=main_menu())

                elif text == "🔍 پیگیری سفارش":
                    send_message(chat_id, "لطفاً شناسه سفارش خود را وارد کنید (مثلاً: ORD-1234)")

            # دکمه‌های اینلاین (Callback)
            elif "callback_query" in update:
                query = update["callback_query"]
                chat_id = query["message"]["chat"]["id"]
                data = query["data"]

                if data == "start":
                    send_message(chat_id, "منوی اصلی:", reply_markup=main_menu())
                elif data == "boys":
                    send_message(chat_id, "👕 *پسرانه*\n- شلوار جین: 250,000 تومان\n- تیشرت کارتونی: 120,000 تومان", reply_markup=products_menu())
                elif data == "girls":
                    send_message(chat_id, "👗 *دخترانه*\n- لباس مجلسی: 420,000 تومان\n- ست شلوارک: 180,000 تومان", reply_markup=products_menu())
                elif data == "baby":
                    send_message(chat_id, "👶 *نوزاد*\n- ست پشمی: 320,000 تومان", reply_markup=products_menu())

# ——— شروع ربات ———
if __name__ == '__main__':
    handle_updates()
