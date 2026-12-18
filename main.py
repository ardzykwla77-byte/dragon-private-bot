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
def control_kb(code):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تم البيع",callback_data=f"sold:{code}"), InlineKeyboardButton("🟢 متاح",callback_data=f"avail:{code}")],
        [InlineKeyboardButton("✏️ تعديل السعر",callback_data=f"edit_price:{code}"), InlineKeyboardButton("✏️ تعديل التفاصيل",callback_data=f"edit_details:{code}")],
        [InlineKeyboardButton("📋 نسخ منشور المتجر",callback_data=f"copy:{code}")],
        [InlineKeyboardButton("🚫 سحب من البيع",callback_data=f"withdraw:{code}"), InlineKeyboardButton("🗑️ حذف",callback_data=f"del:{code}")],
        [InlineKeyboardButton("📊 إحصائيات",callback_data="stats")],
    ])
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load()
    total=len(d["accounts"])
    avail=sum(1 for a in d["accounts"].values() if a["status"]=="avail")
    sold=sum(1 for a in d["accounts"].values() if a["status"]=="sold")
    await update.message.reply_text(f"🐉 بوتك الخاص - DRAGON STORE\n\n📊 إجمالي الحسابات: {total}\n🟢 متاحة: {avail}\n✅ مباعة: {sold}\n\nارسل صورة الحساب + التفاصيل والسعر ويوزر المالك، وأنا أعطيك الرمز براي.\n\nأوامر:\n/list - كل الحسابات\n/stats - الإحصائيات\nارسل الرمز مثل AB3 - لعرض الحساب")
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
        await update.callback_query.message.reply_text(txt)
    else:
        await update.message.reply_text(txt)
async def list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load()
    if not d["accounts"]:
        await update.message.reply_text("لسه مافي حسابات")
        return
    txt="📦 كل الحسابات:\n\n"
    for code,acc in d["accounts"].items():
        emoji={"avail":"🟢","sold":"✅","withdraw":"🚫"}.get(acc["status"],"🟢")
        txt+=f"{emoji} {code} - {acc['price']} - {acc['status']}\n"
    await update.message.reply_text(txt)
async def show_account(update, code):
    d=load()
    acc=d["accounts"].get(code)
    if not acc:
        msg=update.callback_query.message if update.callback_query else update.message
        await msg.reply_text("مافي حساب بالرمز ده")
        return
    txt=f"1- الرمز: {code}\n2- التفاصيل:\n{acc['details']}\n3- السعر: {acc['price']}\n4- اليوزر: {acc['owner']}\nالحالة: {acc['status']}"
    kb=control_kb(code)
    if update.callback_query:
        q=update.callback_query
        try:
            await q.message.delete()
        except:
            pass
        if acc.get("photo"):
            await q.message.reply_photo(acc["photo"], caption=txt, reply_markup=kb)
        else:
            await q.message.reply_text(txt, reply_markup=kb)
    else:
        if acc.get("photo"):
            await update.message.reply_photo(acc["photo"], caption=txt, reply_markup=kb)
        else:
            await update.message.reply_text(txt, reply_markup=kb)
async def handle
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query
    await q.answer()
    try:
        await q.message.delete()
    except:
        pass
    d=load()
    data=q.data
    if data=="stats":
        await stats_cmd(update, context)
        return
    if data.startswith("copy:"):
        code=data.split(":")[1]
        acc=d["accounts"].get(code)
        if acc:
            await q.message.reply_text(make_post(code,acc))
        return
    if data.startswith("sold:"):
        code=data.split(":")[1]
        d["accounts"][code]["status"]="sold"
        save(d)
        await q.message.reply_text(f"{code} تم البيع ✅")
        return
    if data.startswith("avail:"):
        code=data.split(":")[1]
        d["accounts"][code]["status"]="avail"
        save(d)
        await q.message.reply_text(f"{code} رجع متاح 🟢")
        return
    if data.startswith("withdraw:"):
        code=data.split(":")[1]
        d["accounts"][code]["status"]="withdraw"
        save(d)
        await q.message.reply_text(f"{code} سحب 🚫")
        return
    if data.startswith("del:"):
        code=data.split(":")[1]
        d["accounts"].pop(code,None)
        save(d)
        await q.message.reply_text(f"{code} تم حذفه 🗑️")
        return
    if data.startswith("edit_price:"):
        code=data.split(":")[1]
        d["states"][str(q.from_user.id)]={"step":"edit_price","code":code}
        save(d)
        await q.message.reply_text(f"ارسل السعر الجديد لـ {code}")
        return
    if data.startswith("edit_details:"):
        code=data.split(":")[1]
        d["states"][str(q.from_user.id)]={"step":"edit_details","code":code}
        save(d)
        await q.message.reply_text(f"ارسل التفاصيل الجديدة لـ {code}")
        return
def main():
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("list",list_cmd))
    app.add_handler(CommandHandler("stats",stats_cmd))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO | filters.TEXT, handle_message))
    print("Private bot running...")
    app.run_polling()
if __name__=="__main__":
    main()
