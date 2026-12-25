import os, time, json, hmac, hashlib, sqlite3
from urllib.parse import parse_qsl
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse

TOKEN = os.getenv("BOT_TOKEN", "")
DB_PATH = os.getenv("DB_PATH", "/tmp/xrocket_demo.sqlite3")
app = FastAPI(title="xRocket Demo")

def log_action(user_id, action):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS actions(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id TEXT,action TEXT,created_at INTEGER)")
        conn.execute("INSERT INTO actions(user_id,action,created_at) VALUES(?,?,?)",(str(user_id),action,int(time.time())))

def valid_init_data(data):
    if not TOKEN: return True
    if not data: return False
    values=dict(parse_qsl(data,keep_blank_values=True))
    received=values.pop("hash","")
    try: auth_date=int(values.get("auth_date","0"))
    except ValueError: return False
    if not received or abs(time.time()-auth_date)>86400: return False
    check="\\n".join(f"{k}={v}" for k,v in sorted(values.items()))
    secret=hmac.new(b"WebAppData",TOKEN.encode(),hashlib.sha256).digest()
    expected=hmac.new(secret,check.encode(),hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,received)

PAGE = r"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>xRocket Demo</title><style>
*{box-sizing:border-box}html,body{margin:0;background:#050505;color:#f5f5f7;font-family:Arial,Helvetica,sans-serif}body{padding-bottom:86px}.top{height:64px;display:flex;align-items:center;padding:0 20px;gap:26px;font-size:24px;font-weight:700}.close{font-size:30px;font-weight:300}.profile{height:94px;display:flex;align-items:center;gap:14px;padding:0 30px;border-bottom:1px solid #222}.avatar{width:48px;height:48px;border-radius:50%;background:#29323c;display:grid;place-items:center;font-size:25px}.username{font-size:22px}.tabs{display:flex;gap:34px;padding:54px 30px 28px;color:#8e8e93;font-size:19px}.tabs span:first-child{color:#fff}.balance{padding:0 30px 28px}.muted{color:#888;font-size:16px}.amount{font-size:62px;font-weight:700;margin-top:22px}.amount small{font-size:21px}.actions{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;padding:0 30px 34px}.action{text-align:center;font-size:14px;color:#eee}.action .ico{height:68px;border-radius:15px;background:#242529;display:grid;place-items:center;font-size:27px;margin-bottom:12px}.action:nth-child(3) .ico{background:#12304a;color:#2799f5}.action:nth-child(4) .ico{color:#f3c23e}.banner{margin:8px 30px 76px;border-radius:17px;min-height:145px;background:linear-gradient(110deg,#0d624d,#062d5b 65%,#123b5a);padding:24px 28px;display:flex;align-items:center;justify-content:space-between;overflow:hidden}.banner b{font-size:26px}.banner p{font-size:16px;line-height:1.4;margin-bottom:0}.banner .qr{font-size:72px;opacity:.8}.services{padding:0 30px 22px}.services h2{font-size:27px;margin-bottom:32px}.servicegrid{display:grid;grid-template-columns:repeat(3,1fr);gap:34px 16px}.service{min-height:112px}.service .ico{font-size:27px;margin-bottom:20px}.service b{display:block;font-size:17px;margin-bottom:7px}.service small{font-size:13px;color:#858585}.bottom{position:fixed;bottom:0;left:0;right:0;height:76px;background:#090909;border-top:1px solid #292929;display:grid;grid-template-columns:repeat(4,1fr);z-index:5}.bottom button{border:0;background:none;color:#888;font-size:12px}.bottom button.active{color:#248ee8}.bottom i{display:block;font-style:normal;font-size:27px;margin-bottom:5px}.page{display:none}.page.active{display:block}.wallethead{padding:20px 24px}.wallethead h2{font-size:25px}.asset{display:flex;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #333;font-size:17px}.asset span:last-child{margin-left:auto}.coinicon{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:#253b50}.walletbuttons{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:24px}.walletbuttons button,.panelbtn{background:#242529;color:white;border:0;border-radius:12px;padding:17px;font-size:16px}.notice{color:#888;font-size:12px;line-height:1.5;padding:20px 24px}.field{width:100%;padding:14px;background:#222;color:white;border:1px solid #444;border-radius:10px;margin:8px 0 16px}.panel{padding:25px 24px}.panel h2{font-size:25px}.panelbtn{width:100%;background:#1689db;font-weight:bold}
</style></head><body>
<header class="top"><span class="close" onclick="history.back()">×</span><span>xRocket</span><span style="margin-left:auto">⌄　⋮</span></header>
<div class="profile"><div class="avatar">🐱</div><div class="username" id="username">demo_user　›</div><span class="muted" style="margin-left:auto">DEMO</span></div>
<main id="overview" class="page active">
<div class="tabs"><span>Обзор</span><span onclick="go('trade')">Основной</span><span onclick="go('trade')">Торговый</span></div>
<div class="balance"><div class="muted">Общий баланс</div><div class="amount">0.00 <small>USD</small></div></div>
<div class="actions">
<div class="action" onclick="go('wallet')"><div class="ico">↑</div>Вывод</div>
<div class="action" onclick="go('wallet')"><div class="ico">↓</div>Пополнение</div>
<div class="action" onclick="doAction('QR оплата')"><div class="ico">▦</div>QR Оплата</div>
<div class="action" onclick="go('exchange')"><div class="ico">⇅</div>Обмен</div>
<div class="action" onclick="doAction('Перевод')"><div class="ico">⇄</div>Перевод</div>
</div>
<div class="banner"><div><b>QR PAYMENTS</b><p>PAY WITH CRYPTO AT STORES<br>IN SECONDS</p></div><div class="qr">▦</div></div>
<section class="services"><h2>Сервисы</h2><div class="servicegrid">
<div class="service" onclick="go('trade')"><div class="ico" style="color:#2997ef">♧</div><b>Биржа</b><small>BTC • ETH • GRAM</small></div>
<div class="service" onclick="go('p2p')"><div class="ico" style="color:#e77b43">♧</div><b>P2P Маркет</b><small>Локальные валюты</small></div>
<div class="service" onclick="doAction('Купить/Продать')"><div class="ico" style="color:#41b987">↗</div><b>Купить/Продать</b><small>Фиат ↔ Крипта</small></div>
<div class="service" onclick="go('exchange')"><div class="ico" style="color:#f0c13b">⇅</div><b>Обмен</b><small>Без комиссий · демо</small></div>
<div class="service" onclick="go('more')"><div class="ico" style="color:#168fee">∿</div><b>xJourney</b><small>Задания и награды</small></div>
<div class="service" onclick="go('cards')"><div class="ico" style="color:#2899eb">▱</div><b>Криптокарты</b><small>Оплата по всему миру</small></div>
<div class="service" onclick="go('more')"><div class="ico" style="color:#c39b73">♧</div><b>Рефералы</b><small>Приглашай и зарабатывай</small></div>
</div></section>
</main>
<section id="wallet" class="page"><div class="wallethead"><h2>💼 Мой кошелёк</h2><div class="muted">Все балансы виртуальные</div>
<div class="asset"><span class="coinicon">₮</span><b>USDT</b><span>0 USDT</span></div><div class="asset"><span class="coinicon">🚀</span><b>XROCK</b><span>0 XROCK</span></div><div class="asset"><span class="coinicon">＄</span><b>USDC</b><span>0 USDC</span></div><div class="asset"><span class="coinicon">💎</span><b>GRAM</b><span>0 GRAM</span></div><div class="asset"><span class="coinicon">◎</span><b>SOL</b><span>0 SOL</span></div><div class="asset"><span class="coinicon">♦</span><b>ETH</b><span>0 ETH</span></div><div class="asset"><span class="coinicon">₿</span><b>BTC</b><span>0 BTC</span></div><div class="asset"><span class="coinicon">🔴</span><b>TRX</b><span>0 TRX</span></div><div class="asset"><span class="coinicon">🟡</span><b>BNB</b><span>0 BNB</span></div>
<div class="walletbuttons"><button onclick="doAction('Пополнение')">↓ Пополнение</button><button onclick="doAction('Вывод')">↑ Вывод</button></div><button class="panelbtn" style="margin-top:12px" onclick="doAction('Общий баланс')">Общий баланс</button><button class="panelbtn" style="margin-top:12px;background:#242529" onclick="doAction('Перевод между балансами')">Перевод между балансами</button><button class="panelbtn" style="margin-top:12px;background:#242529" onclick="doAction('Повысить безопасность')">Повысить безопасность</button><button class="panelbtn" style="margin-top:12px;background:#242529" onclick="doAction('Отображение балансов')">Отображение балансов</button></div></section>
<section id="trade" class="page panel"><h2>Биржа</h2><p class="muted">BTC • ETH • GRAM</p><div class="asset">BTC / USDT <span>Демо</span></div><div class="asset">ETH / USDT <span>Демо</span></div><button class="panelbtn" onclick="doAction('Тестовый ордер')">Создать тестовый ордер</button></section>
<section id="p2p" class="page panel"><h2>P2P Маркет</h2><p class="muted">Локальные валюты · демонстрация</p><button class="panelbtn" onclick="doAction('Тестовая P2P заявка')">Тестовая заявка</button></section>
<section id="exchange" class="page panel"><h2>Обмен</h2><label>Отдаёте</label><input id="amount" class="field" type="number" value="0"><select id="from" class="field"><option>USDT</option><option>TON</option><option>BTC</option></select><label>Получаете</label><select id="to" class="field"><option>TON</option><option>USDT</option><option>BTC</option></select><button class="panelbtn" onclick="doAction('Обмен '+amount.value+' '+from.value+' на '+to.value)">Обменять · демо</button></section>
<section id="cards" class="page panel"><h2>Криптокарты</h2><p class="muted">Макет карты. Выпуск и платежи недоступны.</p><div class="banner">xRocket　•••• 2048</div></section>
<section id="more" class="page panel"><h2>Рефералы и xJourney</h2><p class="muted">Демо-раздел заданий и наград.</p><button class="panelbtn" onclick="doAction('Реферальный раздел')">Открыть демо-раздел</button></section>
<div class="notice">ДЕМО-ВЕРСИЯ. Балансы равны нулю. Здесь нет реальных активов, пополнений, выводов, переводов, обменов, платежей или торговых операций.</div>
<nav class="bottom"><button class="active" onclick="go('overview',this)"><i>⌂</i>Главная</button><button onclick="go('trade',this)"><i>⌁</i>Торговля</button><button onclick="go('p2p',this)"><i>♙</i>P2P</button><button onclick="go('wallet',this)"><i>▱</i>Кошелёк</button></nav>
<script src="https://telegram.org/js/telegram-web-app.js"></script><script>
const tg=window.Telegram?.WebApp;if(tg){tg.ready();tg.expand();if(tg.initDataUnsafe?.user){document.getElementById('username').textContent=(tg.initDataUnsafe.user.username||tg.initDataUnsafe.user.first_name||'demo_user')+'　›'}}
function go(id,el){document.querySelectorAll('.page').forEach(x=>x.classList.remove('active'));document.getElementById(id).classList.add('active');document.querySelectorAll('.bottom button').forEach(x=>x.classList.remove('active'));if(el)el.classList.add('active');else{const n={overview:0,trade:1,p2p:2,wallet:3}[id];if(n!==undefined)document.querySelectorAll('.bottom button')[n].classList.add('active')}}
async function doAction(action){try{const r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg?.initData||''},body:JSON.stringify({action})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Ошибка');if(tg)tg.showAlert('Демо: действие записано');else alert('Демо: действие записано')}catch(e){if(tg)tg.showAlert(e.message);else alert(e.message)}}
</script></body></html>"""

@app.get("/",response_class=HTMLResponse)
async def home(): return PAGE

@app.get("/health")
async def health(): return {"ok":True}

@app.post("/api/action")
async def action(request:Request):
    data=request.headers.get("X-Telegram-Init-Data","")
    if not valid_init_data(data): raise HTTPException(401,"Откройте приложение через Telegram")
    body=await request.json()
    name=str(body.get("action",""))[:100]
    if not name: raise HTTPException(400,"Не указано действие")
    user_id="guest"
    if data:
        try: user_id=json.loads(dict(parse_qsl(data)).get("user","{}")).get("id","guest")
        except Exception: pass
    log_action(user_id,name)
    return {"ok":True,"demo":True}

async def run_bot():
    if not TOKEN: raise RuntimeError("Set BOT_TOKEN in Railway Variables")
    from aiogram import Bot,Dispatcher
    from aiogram.filters import CommandStart,Command
    from aiogram.types import Message,CallbackQuery,InlineKeyboardMarkup,InlineKeyboardButton,WebAppInfo
    bot=Bot(TOKEN); dp=Dispatcher()
    base=os.getenv("PUBLIC_BASE_URL","").rstrip("/")
    def keyboard():
        rows=[
          [InlineKeyboardButton(text="👛 Кошелёк · 0.00 $",callback_data="wallet")],
          [InlineKeyboardButton(text="⬇ Пополнить",callback_data="deposit"),InlineKeyboardButton(text="⬆ Вывести",callback_data="withdraw")],
          [InlineKeyboardButton(text="🟢 Биржа",callback_data="trade"),InlineKeyboardButton(text="🔄 Обмен",callback_data="exchange")],
          [InlineKeyboardButton(text="💸 Купить/Продать",callback_data="buy"),InlineKeyboardButton(text="🪙 P2P Маркет",callback_data="p2p")],
          [InlineKeyboardButton(text="▦ Оплатить по QR",callback_data="qr"),InlineKeyboardButton(text="🧑‍🤝‍🧑 Рефералы",callback_data="ref")],
          [InlineKeyboardButton(text="‹› Pay API",callback_data="api"),InlineKeyboardButton(text="👨‍💻 Разработчикам",callback_data="dev")],
          [InlineKeyboardButton(text="🧾 Чеки",callback_data="receipts"),InlineKeyboardButton(text="📑 Счета",callback_data="bills"),InlineKeyboardButton(text="🗓 Подписки",callback_data="subs")],
          [InlineKeyboardButton(text="🚀 Об xRocket",callback_data="about"),InlineKeyboardButton(text="🟦 Команды",callback_data="commands")],
          [InlineKeyboardButton(text="⚙️ Настройки",callback_data="settings"),InlineKeyboardButton(text="🔼 Свернуть меню",callback_data="collapse")]
        ]
        if base.startswith("https://"):
            rows.append([InlineKeyboardButton(text="📱 Открыть приложение",web_app=WebAppInfo(url=base))])
        return InlineKeyboardMarkup(inline_keyboard=rows)
    def wallet_keyboard():
        rows=[
          [InlineKeyboardButton(text="·1·",callback_data="asset_1"),InlineKeyboardButton(text="2",callback_data="asset_2"),InlineKeyboardButton(text="3",callback_data="asset_3"),InlineKeyboardButton(text="4 ›",callback_data="asset_4"),InlineKeyboardButton(text="7 »",callback_data="asset_7")],
          [InlineKeyboardButton(text="⬇ Пополнение",callback_data="deposit"),InlineKeyboardButton(text="⬆ Вывод",callback_data="withdraw")],
          [InlineKeyboardButton(text="💼 Общий баланс",callback_data="total")],
          [InlineKeyboardButton(text="🔄 Перевод между балансами",callback_data="internal_transfer")],
          [InlineKeyboardButton(text="🔗 Повысить безопасность",callback_data="security")],
          [InlineKeyboardButton(text="👛 Отображение балансов",callback_data="balance_display")],
          [InlineKeyboardButton(text="⬅ Назад",callback_data="home")]
        ]
        return InlineKeyboardMarkup(inline_keyboard=rows)
    @dp.message(CommandStart())
    async def start(message:Message):
        await message.answer("🚀 <b>xRocket</b> — это демо-бот-кошелёк для получения, отправки, покупки и хранения криптовалюты в Telegram.\n\nО возможностях читай в разделах меню ниже.\n\n<i>Тестовая версия: все балансы виртуальные, реальные платежи и переводы отключены.</i>",reply_markup=keyboard(),parse_mode="HTML")
    @dp.message(Command("menu"))
    async def menu(message:Message): await message.answer("Главное меню:",reply_markup=keyboard())
    @dp.callback_query()
    async def callback(call:CallbackQuery):
        k=call.data or ""
        labels={"wallet":"💼 Мой кошелёк\n\nUSDT: 0 USDT\nXROCK: 0 XROCK\nUSDC: 0 USDC\nGRAM: 0 GRAM\nSOL: 0 SOL\nETH: 0 ETH\nBTC: 0 BTC\nTRX: 0 TRX\nBNB: 0 BNB\n\nЧтобы настроить отображение, выбери раздел в меню ниже.",
        "deposit":"⬇ Пополнение\n\nДемо-режим: реальные депозиты отключены.",
        "withdraw":"⬆ Вывод\n\nДемо-режим: вывод средств отключён.",
        "trade":"🟢 Биржа\n\nДемонстрационный раздел торговых пар.",
        "exchange":"🔄 Обмен\n\nДемо-обмен доступен в Mini App.",
        "buy":"💸 Купить/Продать\n\nРеальные сделки отключены.",
        "p2p":"🪙 P2P Маркет\n\nТолько интерфейсная демонстрация.",
        "qr":"▦ QR-оплата\n\nРеальные платежи недоступны.",
        "ref":"🧑‍🤝‍🧑 Рефералы и xJourney\n\nДемо-раздел.",
        "api":"‹› Pay API · тестовый раздел","dev":"👨‍💻 Разработчикам · тестовый раздел",
        "receipts":"🧾 Чеки · демо","bills":"📑 Счета · демо","subs":"🗓 Подписки · демо",
        "about":"🚀 Об xRocket · демонстрационный проект","commands":"🟦 /start — меню, /menu — показать меню",
        "settings":"⚙️ Настройки · демо","collapse":"Меню свёрнуто. Используй /menu, чтобы открыть его снова."}
        if k=="wallet":
            wallet_text="👛 <b>Мой кошелёк</b>\n\n🟢 <b>USDT:</b> 0 USDT\n🚀 <b>XROCK:</b> 0 XROCK\n🔵 <b>USDC:</b> 0 USDC\n💎 <b>GRAM:</b> 0 GRAM\n◎ <b>SOL:</b> 0 SOL\n♦ <b>ETH:</b> 0 ETH\n₿ <b>BTC:</b> 0 BTC\n🔴 <b>TRX:</b> 0 TRX\n🟡 <b>BNB:</b> 0 BNB\n\nЧтобы настроить отображение, нажми кнопку «Отображение балансов».\n\n<i>Все значения демонстрационные.</i>"
            await call.message.edit_text(wallet_text,reply_markup=wallet_keyboard(),parse_mode="HTML")
        elif k in ("asset_1","asset_2","asset_3","asset_4","asset_7","total","internal_transfer","security","balance_display"):
            extra={"asset_1":"Страница активов 1/7","asset_2":"Страница активов 2/7","asset_3":"Страница активов 3/7","asset_4":"Страница активов 4/7","asset_7":"Страница активов 7/7","total":"Общий баланс: 0.00 USD","internal_transfer":"Перевод между балансами недоступен в демо-режиме.","security":"Настройки безопасности · демо","balance_display":"Отображение балансов · демо"}
            await call.message.edit_text("👛 <b>"+extra[k]+"</b>\n\nВсе балансы виртуальные. Реальные операции отключены.",reply_markup=wallet_keyboard(),parse_mode="HTML")
        elif k=="collapse": await call.message.edit_text(labels[k])
        elif k in labels:
            rows=[]
            if base.startswith("https://"): rows.append([InlineKeyboardButton(text="📱 Открыть приложение",web_app=WebAppInfo(url=base))])
            rows.append([InlineKeyboardButton(text="⬅ Назад в меню",callback_data="home")])
            await call.message.edit_text(labels[k],reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        elif k=="home": await call.message.edit_text("Главное меню:",reply_markup=keyboard())
        await call.answer()
    try: await dp.start_polling(bot)
    finally: await bot.session.close()

if __name__=="__main__":
    import asyncio
    import uvicorn
    async def main():
        import threading
        threading.Thread(target=lambda:uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT","8000"))),daemon=True).start()
        await run_bot()
    asyncio.run(main())
