import requests
import pandas as pd
import time

# ===== تنظیمات =====
symbol = "ETH-USDT"           # جفت‌ارز
interval = "1hour"            # تایم‌فریم
telegram_token = "8087960335:AAE9YX15vfskBSk3aMXxMS5-XHKNVAe3iyQ"
telegram_chat_id = "5036739536"

# ===== تابع ارسال پیام تلگرام =====
def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
    data = {"chat_id": telegram_chat_id, "text": message}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print("خطا در ارسال پیام تلگرام:", e)

# ===== تابع محاسبه RSI =====
def get_rsi(symbol, interval):
    url = f"https://api.kucoin.com/api/v1/market/candles?type={interval}&symbol={symbol}"
    r = requests.get(url).json()
    if "data" not in r:
        print("خطا در گرفتن داده‌ها:", r)
        return None
    
    df = pd.DataFrame(r["data"], columns=["time","open","close","high","low","volume","turnover"])
    df = df.iloc[::-1]  # برعکس کردن تا جدیدترین داده آخر باشد

    df["close"] = pd.to_numeric(df["close"])
    delta = df["close"].diff()

    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)

    roll_up = up.rolling(14).mean()
    roll_down = down.rolling(14).mean()

    rs = roll_up / roll_down
    rsi = 100.0 - (100.0 / (1.0 + rs))

    return round(rsi.iloc[-1], 2)

# ===== اجرای مداوم =====
while True:
    rsi = get_rsi(symbol, interval)
    if rsi is not None:
        print("RSI:", rsi)
        send_telegram_message(f"📊 RSI فعلی {symbol} ({interval}): {rsi}")
    time.sleep(60)  # هر یک دقیقه یکبار چک کند
