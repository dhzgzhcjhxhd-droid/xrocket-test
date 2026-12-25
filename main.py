import os, asyncio, hashlib, hmac, json, time
from urllib.parse import parse_qsl
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse

TOKEN = os.getenv("BOT_TOKEN", "")
app = FastAPI(title="xrocket-test demo")

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>xrocket demo</title><style>
*{box-sizing:border-box}body{margin:0;background:#101116;color:#f5f6fa;font:16px Arial,sans-serif;padding:22px;max-width:620px;margin:auto}.top{display:flex;justify-content:space-between;align-items:center}.muted{color:#9699a6}.card{background:#1b1d26;border:1px solid #303340;border-radius:18px;padding:20px;margin:16px 0}.balance{font-size:32px;font-weight:bold;margin:10px 0}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.btn{background:#262a36;color:white;border:1px solid #414656;border-radius:12px;padding:16px;text-align:center;cursor:pointer}.btn.primary{background:#27ae72;border:0}.coin{display:flex;justify-content:space-between;padding:12px 0;border-bottom:1px solid #303340}.note{font-size:13px;color:#a6a8b2;line-height:1.5}h2{font-size:18px}.tag{color:#55d49b;font-size:12px}</style></head><body>
<div class="top"><div><b style="font-size:22px">xrocket <span class="tag">DEMO</span></b><div class="muted">Тестовый кабинет</div></div><div class="muted" id="user">Гость</div></div>
<div class="card"><div class="muted">Общий баланс (виртуальный)</div><div class="balance">1,250.00 USDT</div><div class="muted">Только демонстрационные средства</div></div>
<div class="grid"><button class="btn primary" onclick="act('Пополнение')">＋ Пополнить</button><button class="btn" onclick="act('Вывод')">↗ Вывести</button><button class="btn" onclick="act('Перевод')">⇄ Перевести</button><button class="btn" onclick="act('Обмен')">⇅ Обменять</button></div>
<div class="card"><h2>Активы</h2><div class="coin"><span>USDT</span><b>1,000.00</b></div><div class="coin"><span>TON</span><b>25.00</b></div><div class="coin"><span>BTC</span><b>0.002</b></div><div class="coin"><span>ETH</span><b>0.15</b></div></div>
<div class="card"><h2>Сервисы</h2><div class="grid"><button class="btn" onclick="act('P2P')">P2P</button><button class="btn" onclick="act('Создать ордер')">Ордер</button></div><p class="note">Учебная имитация интерфейса. Никаких реальных платежей, переводов, кошельков или операций с криптовалютой нет.</p></div>
<div class="card"><h2>Последние действия</h2><div id="history" class="muted">Пока нет действий</div></div>
<script src="https://telegram.org/js/telegram-web-app.js"></script><script>
const tg=window.Telegram?.WebApp;if(tg){tg.ready();tg.expand();document.getElementById('user').textContent=tg.initDataUnsafe?.user?.first_name||'Пользователь'}
async function act(name){try{let r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg?.initData||''},body:JSON.stringify({action:name})});let d=await r.json();if(!r.ok)throw Error(d.detail||'Ошибка');document.getElementById('history').textContent=name+' — записано в демо-журнал';if(tg)tg.showAlert('Демо-действие записано: '+name);else alert('Демо-действие записано: '+name)}catch(e){alert(e.message)}}
</script></body></html>"""

def valid_init_data(data):
    if not TOKEN: return True
    if not data: return False
    values = dict(parse_qsl(data, keep_blank_values=True))
    received = values.pop("hash", "")
    try: auth_date = int(values.get("auth_date", "0"))
    except ValueError: return False
    if not received or abs(time.time()-auth_date)>86400: return False
    check = "\n".join(f"{k}={v}" for k,v in sorted(values.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    return hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), received)

@app.get("/", response_class=HTMLResponse)
async def home(): return PAGE

@app.get("/health")
async def health(): return {"ok": True}

@app.post("/api/action")
async def action(request: Request):
    if not valid_init_data(request.headers.get("X-Telegram-Init-Data", "")):
        raise HTTPException(401, "Откройте приложение через Telegram")
    body = await request.json()
    name = str(body.get("action", ""))[:40]
    if not name: raise HTTPException(400, "Не указано действие")
    print(json.dumps({"demo_action":name,"time":int(time.time())},ensure_ascii=False))
    return {"ok":True,"demo":True,"action":name}

async def run_bot():
    if not TOKEN: raise RuntimeError("Set BOT_TOKEN in Railway Variables")
    from aiogram import Bot, Dispatcher
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
    from aiogram.filters import CommandStart
    from aiogram.types import Message
    bot=Bot(TOKEN); dp=Dispatcher()
    @dp.message(CommandStart())
    async def start(message: Message):
        base=os.getenv("PUBLIC_BASE_URL","").rstrip("/")
        if not base.startswith("https://"):
            await message.answer("Бот работает. Добавьте PUBLIC_BASE_URL с HTTPS-доменом веб-сервиса Railway.")
            return
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Открыть демо-приложение",web_app=WebAppInfo(url=base))]])
        await message.answer("Это тестовый интерфейс с виртуальными балансами. Реальных операций нет.",reply_markup=kb)
    try: await dp.start_polling(bot)
    finally: await bot.session.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
