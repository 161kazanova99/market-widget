import os
from datetime import datetime, timezone, timedelta
import requests
import yfinance as yf

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def get_moex() -> str:
    url = "https://moex.com"
    try:
        res = requests.get(url, timeout=10).json()
        cols = res["marketdata"]["columns"]
        row = res["marketdata"]["data"][0]
        price = row[cols.index("CURRENTVALUE")]
        change = row[cols.index("LASTCHANGEPRC")]
        if price is None:
            return "⚪ <b>IMOEX:</b> нет данных"
        emoji = "🟢" if change >= 0 else "🔴"
        sign = "+" if change >= 0 else ""
        return f"{emoji} <b>IMOEX:</b> {price:,.2f} ({sign}{change:.2f}%)"
    except Exception:
        return "⚪ <b>IMOEX:</b> ошибка загрузки"

def get_us_indices() -> str:
    tickers = {"^GSPC": "S&P 500", "^IXIC": "NASDAQ", "^NYA": "NYSE"}
    lines = []
    for symbol, name in tickers.items():
        try:
            hist = yf.Ticker(symbol).history(period="2d")
            if len(hist) >= 2:
                prev_close = hist["Close"].iloc[-2]
                curr = hist["Close"].iloc[-1]
                change = ((curr - prev_close) / prev_close) * 100
                emoji = "🟢" if change >= 0 else "🔴"
                sign = "+" if change >= 0 else ""
                lines.append(f"{emoji} <b>{name}:</b> {curr:,.2f} ({sign}{change:.2f}%)")
            elif len(hist) == 1:
                curr = hist["Close"].iloc[-1]
                lines.append(f"⚪ <b>{name}:</b> {curr:,.2f} (0.00%)")
        except Exception:
            lines.append(f"⚪ <b>{name}:</b> ошибка загрузки")
    return "\n".join(lines)

def main():
    msk_time = datetime.now(timezone(timedelta(hours=3))).strftime("%H:%M (МСК)")
    text = (
        f"📊 <b>ЕЖЕЧАСНАЯ СВОДКА РЫНКОВ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{get_moex()}\n"
        f"{get_us_indices()}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <i>Время: {msk_time}</i>"
    )
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}, timeout=15)

if __name__ == "__main__":
    main()
