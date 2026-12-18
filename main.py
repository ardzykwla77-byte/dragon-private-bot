import os, json, re
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
TOKEN = os.getenv("BOT_TOKEN_PRIVATE")
DATA_FILE = "private_data.json"

def load():
    try:
        with open(DATA_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"accounts":{}, "next_index":0, "states":{}}
def save(d):
    with open(DATA_FILE,"w",encoding="utf-8") as f:
        json.dump(d,f,ensure_ascii=False,indent=2)
def index_to_code(n):
    if n < 260:
        return f"{chr(65+n//10)}{n%10}"
    n2 = n-260
    first = chr(65 + n2//260)
    second = chr(65 + (n2//10)%26)
    return f"{first}{second}{n2%10}"
def make_post(code, acc):
    return f"""{code}
{acc['details']}
——
السعر :: {acc['price']}
للشراء ::
للتواصل: t.me/DRAAGON_STORE
لشحن الالعاب والتطبيقات الرقمية لينك الواتساب
https://wa.me/249119641235?s=t"""

# --- المسح التلقائي ---
async def clean_old(update, context):
    chat_id = update.effective_chat.id
    # امسح ردود البوت القديمة
    for mid in context.user_data.get("bot_msgs", []):
        try:
            await context.bot.delete_message(chat_id, mid)
        except:
            pass
    # امسح رسالتك القديمة
    old_user = context.user_data.get("last_user_msg")
    new_user = update.message.message_id if update.message else None
    if old_user and old_user != new_user:
        try:
            await context.bot.delete_message(chat_id, old_user)
        except:
            pass
    context.user_data["bot_msgs"] = []
    if new_user:
        context.user_data["last_user_msg"] = new_user

async def send_track(context, chat_id, text=None, photo=None, caption=None, reply_markup=None):
    if photo:
        m = await context.bot.send_photo(chat_id, photo, caption=caption, reply_markup=reply_markup)
    else:
        m = await context.bot.send_message(chat_id, text, reply_markup=reply_markup)
    context.user_data.setdefault("bot_msgs", []).append(m.message_id)
    return m

def control_kb(code):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تم البيع",callback_data=f"sold:{code}"), InlineKeyboardButton("🟢 متاح",callback_data=f"avail:{code}")],
        [InlineKeyboardButton("✏️ تعديل السعر",callback_data=f"edit_price:{code}"), InlineKeyboardButton("✏️ تعديل التفاصيل",callback_data=f"edit_details:{code}")],
        [InlineKeyboardButton("📋 نسخ منشور المتجر",callback_data=f"copy:{code}")],
        [InlineKeyboardButton("🚫 سحب من البيع",callback_data=f"withdraw:{code}"), InlineKeyboardButton("🗑️ حذف",callback_data=f"del:{code}")],
        [InlineKeyboardButton("📊 إحصائيات",callback_data="stats")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await clean_old(update, context)
    d=load()
    total=len(d["accounts"])
    avail=sum(1 for a in d["accounts"].values() if a["status"]=="avail")
    sold=sum(1 for a in d["accounts"].values() if a["status"]=="sold")
    await send_track(context, update.effective_chat.id, f"🐉 بوتك الخاص - DRAGON STORE\n\n📊 إجمالي الحسابات: {total}\n🟢 متاحة: {avail}\n✅ مباعة: {sold}\n\nارسل صورة الحساب + التفاصيل والسعر ويوزر المالك، وأنا أعطيك الرمز براي.\n\nأوامر:\n/list - كل الحسابات\n/stats - الإحصائيات\nارسل الرمز مثل AB3 - لعرض الحساب")

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load()
    total=len(d["accounts"])
    avail=[a for a in d["accounts"].values() if a["status"]=="avail"]
    sold=[a for a in d["accounts"].values() if a["status"]=="sold"]
    withdrawn=sum(1 for a in d["accounts"].values() if a["status"]=="withdraw")
    total_sales=0
    for a in sold:
        try:
            total_sales+=int(re.findall(r'\d+',a["price"])[0])
        except:
            pass
    txt=f"📊 إحصائيات متجرك\n\n📦 إجمالي الحسابات: {total}\n🟢 متاحة هسي: {len(avail)}\n✅ تم بيعها: {len(sold)}\n🚫 مسحوبة: {withdrawn}\n💰 إجمالي المبيعات: {total_sales}$"
    if update.callback_query:
        await update.callback_query.answer()
        try:
            await update.callback_query.message.delete()
        except:
            pass
        await send_track(context, update.effective_chat.id, txt)
    else:
        await clean_old(update, context)
        await send_track(context, update.effective_chat.id, txt)

async def list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await clean_old(update, context)
    d=load()
    if not d["accounts"]:
        await send_track(context, update.effective_chat.id, "لسه مافي حسابات")
        return
    txt="📦 كل الحسابات:\n\n"
    for code,acc in d["accounts"].items():
        emoji={"avail":"🟢","sold":"✅","withdraw":"🚫"}.get(acc["status"],"🟢")
        txt+=f"{emoji} {code} - {acc['price']} - {acc['status']}\n"
    await send_track(context, update.effective_chat.id, txt)

async def show_account(update, code):
    d=load()
    acc=d["accounts"].get(code)
 
