import requests
import time
import hashlib
import re
import threading
import os
from flask import Flask
from datetime import datetime, timedelta

# ——————————————— FLASK WEB SERVER (Render Health Check) ———————————————
app = Flask(__name__)

@app.route('/')
def home():
    return "MK BOT is running and active!"

# ——————————————— CONFIG ———————————————
BOT_TOKEN = "8587939282:AAGY_-xTp79_Iqx5h347Rof35LYaduPMkis"
CHAT_ID   = "-1002591711167"
API_URL   = "http://51.77.216.195/crapi/konek/viewstats"
TOKEN     = "RFNTRDRSQoqDmGJ3ZneFd4eSZWR2l2NIU2-OhIFli3V7iopCfYp1"

CHANNEL_LINK = "https://t.me/TECH_BD_BY_MUSTAFIZUR"
PANEL_LINK   = "https://t.me/MK_NUMBER1_BOT"

COUNTRY_MAP = {
    "880": "🇧🇩", "91": "🇮🇳", "92": "🇵🇰", "94": "🇱🇰", "977": "🇳🇵", "971": "🇦🇪", "966": "🇸🇦", "968": "🇴🇲", "965": "🇰🇼", "974": "🇶🇦", 
    "973": "🇧🇭", "967": "🇾🇪", "962": "🇯🇴", "961": "🇱🇧", "963": "🇸🇾", "964": "🇮🇶", "98": "🇮🇷", "90": "🇹🇷", "86": "🇨🇳", "81": "🇯🇵", 
    "82": "🇰🇷", "60": "🇲🇾", "65": "🇸🇬", "66": "🇹🇭", "62": "🇮🇩", "84": "🇻🇳", "63": "🇵🇭", "855": "🇰🇭", "856": "🇱🇦", "95": "🇲🇲", 
    "93": "🇦🇫", "992": "🇹🇯", "993": "🇹🇲", "994": "🇦🇿", "995": "🇬🇪", "996": "🇰🇬", "998": "🇺🇿", "852": "🇭🇰", "886": "🇹🇼", "7": "🇷🇺",
    "44": "🇬🇧", "49": "🇩🇪", "33": "🇫🇷", "39": "🇮🇹", "34": "🇪🇸", "31": "🇳🇱", "32": "🇧🇪", "41": "🇨🇭", "43": "🇦🇹", "46": "🇸🇪", 
    "47": "🇳🇴", "45": "🇩🇰", "351": "🇵🇹", "30": "🇬🇷", "353": "🇮🇪", "358": "🇫🇮", "48": "🇵🇱", "420": "🇨🇿", "36": "🇭🇺", "40": "🇷🇴", 
    "380": "🇺🇦", "359": "🇧🇬", "381": "🇷🇸", "385": "🇭আর", "354": "🇮🇸", "370": "🇱🇹", "371": "🇱🇻", "372": "🇪🇪", "376": "🇦🇩", "356": "🇲🇹",
    "1": "🇺🇸", "52": "🇲🇽", "55": "🇧🇷", "54": "🇦🇷", "57": "🇨🇴", "56": "🇨🇱", "51": "🇵🇪", "58": "🇻🇪", "593": "🇪🇨", 
    "591": "🇧🇴", "595": "🇵🇾", "598": "🇺🇾", "506": "🇨🇷", "507": "🇵🇦", "502": "🇬🇹", "503": "🇸🇻", "504": "🇭🇳", "505": "🇳🇮", "53": "🇨🇺",
    "20": "🇪🇬", "234": "🇳🇬", "27": "🇿🇦", "254": "🇰🇪", "212": "🇲🇦", "213": "🇩🇿", "216": "🇹🇳", "218": "🇱🇾", "249": "🇸🇩", "251": "🇪🇹", 
    "233": "🇬🇭", "225": "🇨🇮", "221": "🇸🇳", "255": "🇹🇿", "256": "🇺🇬", "260": "🇿🇲", "263": "🇿🇼", "244": "🇦🇴", "237": "🇨🇲", "264": "🇳🇦",
    "61": "🇦🇺", "64": "🇳🇿", "679": "🇫🇯", "675": "🇵🇬"
}

seen = set()

def mask_number(num):
    digits = re.sub(r'\D', '', str(num))
    if len(digits) < 8: return num
    return f"{digits[:3]}....{digits[-4:]}"

def extract_otp(text):
    cleaned = re.sub(r'[\s\-\–\—\_\.\,\;\:\/\\]+', '', str(text))
    matches = re.findall(r'\d{3,8}', cleaned)
    if not matches: return "N/A"
    for m in matches:
        if 4 <= len(m) <= 6: return m
    return matches[0]

def get_sms():
    now = datetime.now()
    dt2 = now.strftime("%Y-%m-%d %H:%M:%S")
    dt1 = (now - timedelta(days=5)).strftime("%Y-%m-%d 00:00:00")
    params = {"token": TOKEN, "dt1": dt1, "dt2": dt2, "records": 150}
    try:
        r = requests.get(API_URL, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            if data.get("status") == "success":
                return data.get("data", [])
    except Exception as e:
        print("API Error:", e)
    return []

def send_telegram(text, otp):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    reply_markup = {
        "inline_keyboard": [
            [{"text": f"🔒  {otp}", "copy_text": {"text": otp}}],
            [{"text": "💡 MAIN CHANNEL 💡", "url": CHANNEL_LINK},
             {"text": "📩 PANEL 📩", "url": PANEL_LINK}]
        ]
    }
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True, "reply_markup": reply_markup}
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Telegram Send Error: {e}")

def bot_worker():
    print("🌍 MK BOT IS RUNNING...")
    while True:
        sms_list = get_sms()
        for sms in sms_list:
            unique = str(sms.get("dt", "")) + str(sms.get("num", "")) + str(sms.get("message", ""))
            msg_hash = hashlib.md5(unique.encode()).hexdigest()
            if msg_hash in seen: continue
            seen.add(msg_hash)

            num_raw = str(sms.get("num", ""))
            digits_only = re.sub(r'\D', '', num_raw)
            country_flag = "🌍" 
            for code in sorted(COUNTRY_MAP.keys(), key=len, reverse=True):
                if digits_only.startswith(code.replace("-", "")):
                    country_flag = COUNTRY_MAP[code]
                    break

            otp = extract_otp(sms.get("message", ""))
            masked_num = mask_number(num_raw)
            cli_name = sms.get('cli', 'MK').upper()
            header_text = cli_name if "MK~" in cli_name else f"MK~{cli_name}"

            message = f"<b>{header_text} | {country_flag} {masked_num}</b>\n<b>#English</b>"
            send_telegram(message, otp)
        time.sleep(6)

if __name__ == "__main__":
    # ব্যাকগ্রাউন্ডে বট চালানোর জন্য থ্রেড শুরু করা হলো
    threading.Thread(target=bot_worker, daemon=True).start()
    
    # Render এর জন্য Flask সার্ভার চালু করা (Port 10000)
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)