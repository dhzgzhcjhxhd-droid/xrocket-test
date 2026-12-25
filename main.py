import os, asyncio, hashlib, hmac, json, time, sqlite3
from pathlib import Path
from urllib.parse import parse_qsl
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse

TOKEN = os.getenv("BOT_TOKEN", "")
DB_PATH = os.getenv("DB_PATH", "/tmp/xrocket_demo.sqlite3")
app = FastAPI(title="xrocket test demo")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS actions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, action TEXT, details TEXT, created_at INTEGER)")
    return conn

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1"><title>xrocket | Demo</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#101116;color:#f5f6fa;font:15px Arial,sans-serif;padding:18px 16px 90px;max-width:640px;margin:auto}.top{display:flex;justify-content:space-between;align-items:center;padding:8px 2px 18px}.logo{font-size:24px;font-weight:800;letter-spacing:-1px}.pill{font-size:10px;color:#50d49b;border:1px solid #286d50;padding:4px 7px;border-radius:20px}.muted{color:#9699a6}.card{background:#1b1d26;border:1px solid #303340;border-radius:18px;padding:18px;margin:12px 0}.balance{font-size:34px;font-weight:750;margin:12px 0 5px}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.btn{background:#262a36;color:white;border:1px solid #414656;border-radius:13px;padding:15px 10px;text-align:center;cursor:pointer;font-size:14px}.btn.primary{background:#28aa75;border:0;color:#061b12;font-weight:bold}.btn:active{transform:scale(.98)}h2{font-size:17px;margin:0 0 14px}.coin{display:flex;justify-content:space-between;padding:13px 0;border-bottom:1px solid #303340}.coin:last-child{border:0}.tag{color:#55d49b;font-size:12px}.nav{position:fixed;bottom:0;left:0;right:0;background:#171922;border-top:1px solid #303340;display:flex;justify-content:center;gap:6px;padding:10px 4px calc(10px + env(safe-area-inset-bottom));z-index:3}.nav button{background:transparent;color:#aeb2bf;border:0;padding:8px 10px;font-size:11px}.nav button.active{color:#55d49b}.section{display:none}.section.active{display:block}.note{font-size:12px;color:#a6a8b2;line-height:1.5}.field{width:100%;background:#11131a;border:1px solid #414656;border-radius:10px;color:white;padding:13px;margin:7px 0 12px}.row{display:flex;justify-content:space-between;gap:10px;align-items:center}.history{padding:10px 0;border-bottom:1px solid #303340}
</style></head><body>
<div class="top"><div><div class="logo">xrocket <span class="tag">●</span></div><div class="muted">Тестовый кабинет</div></div><span class="pill">DEMO MODE</span></div>
<div class="section active" id="home">
<div class="card"><div class="muted">Общий баланс · виртуальный</div><div class="balance">1,250.00 <span style="font-size:16px">USDT</span></div><div class="muted">≈ $1,250.00</div></div>
<div class="grid"><button class="btn primary" onclick="openSection('wallet')">＋ Пополнить</button><button class="btn" onclick="openSection('wallet')">↗ Вывести</button><button class="btn" onclick="openSection('wallet')">⇄ Перевести</button><button class="btn" onclick="openSection('exchange')">⇅ Обменять</button></div>
<div class="card"><h2>Мои активы</h2><div class="coin"><span>🟢 USDT</span><b>1,000.00</b></div><div class="coin"><span>💎 TON</span><b>25.00</b></div><div class="coin"><span>₿ BTC</span><b>0.002</b></div><div class="coin"><span>◆ ETH</span><b>0.15</b></div><div class="coin"><span>GRAM</span><b>500</b></div></div>
<div class="card"><h2>Сервисы</h2><div class="grid"><button class="btn" onclick="openSection('trade')">📈 Торговля</button><button class="btn" onclick="openSection('p2p')">🤝 P2P</button><button class="btn" onclick="openSection('cards')">💳 Карты</button><button class="btn" onclick="openSection('more')">🎁 Бонусы</button></div></div>
</div>
<div class="section" id="wallet"><div class="card"><h2>Кошелёк</h2><p class="muted">Выберите тестовую операцию</p><div class="grid"><button class="btn primary" onclick="act('Пополнение')">Пополнить</button><button class="btn" onclick="act('Вывод')">Вывести</button><button class="btn" onclick="act('Перевод')">Перевести</button><button class="btn" onclick="openSection('history')">История</button></div><p class="note">Операции только симулируются. Средства виртуальные.</p></div></div>
<div class="section" id="exchange"><div class="card"><h2>Обмен валют</h2><label class="muted">Отдаёте</label><input class="field" id="fromAmount" type="number" value="10"><select class="field" id="fromCoin"><option>USDT</option><option>TON</option><option>BTC</option><option>ETH</option></select><label class="muted">Получаете</label><select class="field" id="toCoin"><option>TON</option><option>USDT</option><option>BTC</option><option>ETH</option></select><button class="btn primary" style="width:100%" onclick="act('Обмен '+document.getElementById('fromAmount').value+' '+document.getElementById('fromCoin').value+' → '+document.getElementById('toCoin').value)">Обменять · демо</button></div></div>
<div class="section" id="trade"><div class="card"><h2>Торговля</h2><div class="coin"><span>BTC / USDT</span><b>96,420.00</b></div><div class="coin"><span>TON / USDT</span><b>1.82</b></div><div class="coin"><span>ETH / USDT</span><b>3,210.00</b></div><div class="grid"><button class="btn primary" onclick="act('Создать ордер BUY')">Купить</button><button class="btn" onclick="act('Создать ордер SELL')">Продать</button></div><p class="note">Цены и ордера демонстрационные, не рыночные.</p></div></div>
<div class="section" id="p2p"><div class="card"><h2>P2P-маркет</h2><div class="coin"><span>Покупка USDT · Demo Trader</span><b>1.001 $</b></div><div class="coin"><span>Продажа USDT · Fast Pay</span><b>0.998 $</b></div><button class="btn primary" style="width:100%;margin-top:12px" onclick="act('P2P тестовая заявка')">Создать тестовую заявку</button><p class="note">Нет реальных контрагентов или платежей.</p></div></div>
<div class="section" id="cards"><div class="card"><h2>Криптокарты</h2><div style="background:linear-gradient(120deg,#263d59,#152b3c);border-radius:16px;padding:22px;margin:12px 0"><div class="row"><b>xrocket</b><span>VISA · DEMO</span></div><div style="font-size:21px;letter-spacing:3px;margin:30px 0 15px">•••• •••• •••• 2048</div><div class="row"><span>DEMO USER</span><span>12/29</span></div></div><button class="btn" style="width:100%" onclick="act('Выпуск демо-карты')">Выпустить демо-карту</button><p class="note">Виртуальная иллюстрация, карта не существует.</p></div></div>
<div class="section" id="more"><div class="card"><h2>Бонусы и рефералы</h2><div class="coin"><span>Реферальные приглашения</span><b>3</b></div><div class="coin"><span>xJourney</span><b>Уровень 1</b></div><button class="btn primary" style="width:100%;margin-top:12px" onclick="act('Получить реферальную ссылку')">Моя реферальная ссылка</button></div></div>
<div class="section" id="history"><div class="card"><h2>История действий</h2><div id="historyList" class="muted">Пока нет действий в этой сессии</div></div></div>
<div class="card"><p class="note">Демонстрационный проект. Балансы, цены, карты, переводы, пополнения и выводы вымышленные. Реальные деньги и криптовалюта не принимаются и не отправляются.</p></div>
<div class="nav"><button class="active" onclick="openSection('home',this)">⌂<br>Главная</button><button onclick="openSection('wallet',this)">◉<br>Кошелёк</button><button onclick="openSection('trade',this)">⌁<br>Торговля</button><button onclick="openSection('p2p',this)">⇄<br>P2P</button><button onclick="openSection('more',this)">•••<br>Ещё</button></div>
<script src="https://telegram.org/js/telegram-web-app.js"></script><script>
const tg=window.Telegram?.WebApp;if(tg){tg.ready();tg.expand()}
function openSection(id,el){document.querySelectorAll('.section').forEach(x=>x.classList.remove('active'));document.getElementById(id).classList.add('active');document.querySelectorAll('.nav button').forEach(x=>x.classList.remove('active'));if(el)el.classList.add('active');else{let idx={home:0,wallet:1,trade:2,p2p:3,more:4}[id];if(idx!==undefined)document.querySelectorAll('.nav button')[idx].classList.add('active')}}
async function act(name){try{let r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg?.initData||''},body:JSON.stringify({action:name})});let d=await r.json();if(!r.ok)throw Error(d.detail||'Ошибка');let item=document.createElement('div');item.className='history';item.textContent=name+' · только что';document.getElementById('historyList').prepend(item);if(tg)tg.showAlert('Демо-действие записано: '+name);else alert('Демо-действие записано: '+name)}catch(e){if(tg)tg.showAlert(e.message);else alert(e.message)}}
</script></body></html>"""

def valid_init_data(data):
    if not TOKEN: return True
    if not data: return False
    values = dict(parse_qsl(data, keep_blank_values=True))
    received = values.pop("hash", "")
    try: auth_date = int(values.get("auth_date", "0"))
    except ValueError: return False
    if not received or abs(time.time()-auth_date)>86400: return False
    check = "\\n".join(f"{k}={v}" for k,v in sorted(values.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    return hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), received)

@app.get("/", response_class=HTMLResponse)
async def home(): return PAGE

@app.get("/health")
async def health(): return {"ok": True}

@app.post("/api/action")
async def action(request: Request):
    init_data=request.headers.get("X-Telegram-Init-Data", "")
    if not valid_init_data(init_data): raise HTTPException(401, "Откройте приложение через Telegram")
    body=await request.json()
    name=str(body.get("action", ""))[:100]
    if not name: raise HTTPException(400, "Не указано действие")
    user_id="guest"
    if init_data:
        try: user_id=json.loads(dict(parse_qsl(init_data)).get("user","{}")).get("id","guest")
        except Exception: pass
    with db() as conn: conn.execute("INSERT INTO actions(user_id,action,details,created_at) VALUES(?,?,?,?)",(str(user_id),name,"demo",int(time.time())))
    print(json.dumps({"demo_action":name,"user_id":str(user_id)},ensure_ascii=False))
    return {"ok":True,"demo":True,"action":name}

async def run_bot():
    if not TOKEN: raise RuntimeError("Set BOT_TOKEN in Railway Variables")
    from aiogram import Bot, Dispatcher, F
    from aiogram.filters import CommandStart, Command
    from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
    bot=Bot(TOKEN); dp=Dispatcher()
    base=os.getenv("PUBLIC_BASE_URL","").rstrip("/")
    def menu():
        rows=[]
        if base.startswith("https://"):
            rows.append([InlineKeyboardButton(text="🚀 Открыть Mini App",web_app=WebAppInfo(url=base))])
        rows += [
          [InlineKeyboardButton(text="💼 Кошелёк",callback_data="wallet"),InlineKeyboardButton(text="📊 Балансы",callback_data="balances")],
          [InlineKeyboardButton(text="➕ Пополнить",callback_data="deposit"),InlineKeyboardButton(text="➖ Вывести",callback_data="withdraw")],
          [InlineKeyboardButton(text="🔁 Перевод",callback_data="transfer"),InlineKeyboardButton(text="💱 Обмен",callback_data="exchange")],
          [InlineKeyboardButton(text="📈 Торговля",callback_data="trade"),InlineKeyboardButton(text="🤝 P2P",callback_data="p2p")],
          [InlineKeyboardButton(text="💳 Карты",callback_data="cards"),InlineKeyboardButton(text="🎁 Бонусы",callback_data="bonus")],
          [InlineKeyboardButton(text="📜 История",callback_data="history"),InlineKeyboardButton(text="ℹ️ Помощь",callback_data="help")]
        ]
        return InlineKeyboardMarkup(inline_keyboard=rows)
    @dp.message(CommandStart())
    async def start(message: Message):
        await message.answer("🚀 <b>xrocket · тестовая версия</b>\n\nДобро пожаловать! Здесь можно изучить меню, открыть Mini App и проверить демонстрационные сценарии.\n\n<blockquote>Все балансы и операции виртуальные. Реальные платежи и переводы отключены.</blockquote>",reply_markup=menu(),parse_mode="HTML")
    @dp.message(Command("menu"))
    async def show_menu(message: Message): await message.answer("Главное меню:",reply_markup=menu())
    @dp.callback_query()
    async def callbacks(call: CallbackQuery):
        key=call.data or ""
        descriptions={
          "wallet":"💼 <b>Кошелёк</b>\nУправление виртуальными активами и демо-операциями.",
          "balances":"📊 <b>Балансы</b>\nUSDT: 1,000.00\nTON: 25.00\nBTC: 0.002\nETH: 0.15\nGRAM: 500",
          "deposit":"➕ <b>Пополнение</b>\nВ демо-режиме пополнение только имитируется. Открой Mini App, чтобы записать тестовое действие.",
          "withdraw":"➖ <b>Вывод</b>\nРеальный вывод отключён. Можно проверить только демонстрационный сценарий.",
          "transfer":"🔁 <b>Перевод</b>\nТестовые переводы не отправляют средства.",
          "exchange":"💱 <b>Обмен</b>\nДемо-обмен между виртуальными активами доступен в Mini App.",
          "trade":"📈 <b>Торговля</b>\nВиртуальные котировки и тестовые ордера — в Mini App.",
          "p2p":"🤝 <b>P2P</b>\nДемонстрация интерфейса P2P. Нет реальных объявлений и контрагентов.",
          "cards":"💳 <b>Карты</b>\nТолько визуальный макет виртуальной карты.",
          "bonus":"🎁 <b>Бонусы и xJourney</b>\nДемонстрационные реферальные и бонусные разделы.",
          "history":"📜 <b>История</b>\nИстория тестовых действий отображается в Mini App.",
          "help":"ℹ️ <b>Помощь</b>\nКоманды: /start — главное меню, /menu — открыть меню. Все функции тестовые."
        }
        if key=="home":
            await call.message.edit_text("Главное меню:",reply_markup=menu())
        elif key in descriptions:
            kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅️ Главное меню",callback_data="home")]])
            if base.startswith("https://"):
                kb.inline_keyboard.insert(0,[InlineKeyboardButton(text="🚀 Открыть Mini App",web_app=WebAppInfo(url=base))])
            await call.message.edit_text(descriptions[key],reply_markup=kb,parse_mode="HTML")
        await call.answer()
    try: await dp.start_polling(bot)
    finally: await bot.session.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
