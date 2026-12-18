import os,json,re
from datetime import datetime
from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import Application,CommandHandler,CallbackQueryHandler,MessageHandler,ContextTypes,filters
TOKEN=os.getenv("BOT_TOKEN_PRIVATE")
F="private_data.json"
def load():
 try:
  with open(F,encoding="utf-8") as f:return json.load(f)
 except:return{"accounts":{},"next_index":0,"states":{}}
def save(d):
 with open(F,"w",encoding="utf-8") as f:json.dump(d,f,ensure_ascii=False,indent=2)
def code(n):
 if n<260:return f"{chr(65+n//10)}{n%10}"
 n2=n-260;return f"{chr(65+n2//260)}{chr(65+(n2//10)%26)}{n2%10}"
def post(c,a):return f"{c}\n{a['details']}\n——\nالسعر :: {a['price']}\nللشراء ::\n\nللتواصل: t.me/DRAAGON_STORE\nلشحن الالعاب والتطبيقات الرقمية لينك الواتساب\nhttps://wa.me/249119641235?s=t"
def kb(c):return InlineKeyboardMarkup([[InlineKeyboardButton("✅ تم البيع",callback_data=f"sold:{c}"),InlineKeyboardButton("🟢 متاح",callback_data=f"avail:{c}")],[InlineKeyboardButton("✏️ تعديل السعر",callback_data=f"edit_price:{c}"),InlineKeyboardButton("✏️ تعديل التفاصيل",callback_data=f"edit_details:{c}")],[InlineKeyboardButton("📋 نسخ منشور المتجر",callback_data=f"copy:{c}")],[InlineKeyboardButton("🚫 سحب من البيع",callback_data=f"withdraw:{c}"),InlineKeyboardButton("🗑️ حذف",callback_data=f"del:{c}")],[InlineKeyboardButton("📊 إحصائيات",callback_data="stats")]])
async def start(u,c):
 d=load();t=len(d["accounts"]);av=sum(1 for a in d["accounts"].values() if a["status"]=="avail");so=sum(1 for a in d["accounts"].values() if a["status"]=="sold")
 await u.message.reply_text(f"🐉 بوتك الخاص - DRAGON STORE\n\n📊 إجمالي الحسابات: {t}\n🟢 متاحة: {av}\n✅ مباعة: {so}\n\nارسل صورة الحساب + التفاصيل والسعر ويوزر المالك، وأنا أعطيك الرمز براي.\n\nأوامر:\n/list - كل الحسابات\n/stats - الإحصائيات\nارسل الرمز مثل AB3 - لعرض الحساب")
async def stats_cmd(u,c):
 d=load();t=len(d["accounts"]);av=[a for a in d["accounts"].values() if a["status"]=="avail"];so=[a for a in d["accounts"].values() if a["status"]=="sold"];wd=sum(1 for a in d["accounts"].values() if a["status"]=="withdraw");tot=0
 for a in so:
  try:tot+=int(re.findall(r'\d+',a["price"])[0])
  except:pass
 txt=f"📊 إحصائيات متجرك\n\n📦 إجمالي: {t}\n🟢 متاحة: {len(av)}\n✅ مباعة: {len(so)}\n🚫 مسحوبة: {wd}\n💰 إجمالي المبيعات: {tot}$"
 if u.callback_query:await u.callback_query.answer();await u.callback_query.message.reply_text(txt)
 else:await u.message.reply_text(txt)
async def list_cmd(u,c):
 d=load()
 if not d["accounts"]:await u.message.reply_text("لسه مافي حسابات");return
 txt="📦 كل الحسابات:\n\n"
 for k,a in d["accounts"].items():txt+=f"{'🟢' if a['status']=='avail' else '✅' if a['status']=='sold' else '🚫'} {k} - {a['price']} - {a['status']}\n"
 await u.message.reply_text(txt)
async def show(u,code):
 d=load();a=d["accounts"].get(code)
 if not a:
  m=u.callback_query.message if u.callback_query else u.message;await m.reply_text("مافي حساب بالرمز ده");return
 txt=f"1- الرمز: {code}\n2- التفاصيل:\n{a['details']}\n3- السعر: {a['price']}\n4- اليوزر: {a['owner']}\nالحالة: {a['status']}"
 if u.callback_query:
  q=u.callback_query
  try:await q.message.delete()
  except:pass
  await q.message.reply_photo(a["photo"],caption=txt,reply_markup=kb(code)) if a.get("photo") else await q.message.reply_text(txt,reply_markup=kb(code))
 else:await u.message.reply_photo(a["photo"],caption=txt,reply_markup=kb(code)) if a.get("photo") else await u.message.reply_text(txt,reply_markup=kb(code))
async def handle(u,c):
 d=load();uid=str(u.effective_user.id);text=(u.message.caption or u.message.text or "").strip()
 if re.fullmatch(r'[A-Z]{1,3}[0-9]',text):await show(u,text);return
 st=d["states"].get(uid)
 if st:
  cd=st["code"] if "code" in st else None
  if st["step"]=="edit_price":d["accounts"][cd]["price"]=text;d["states"].pop(uid);save(d);await u.message.reply_text(f"تم تعديل سعر {cd}");await show(u,cd);return
  if st["step"]=="edit_details":d["accounts"][cd]["details"]=text;d["states"].pop(uid);save(d);await u.message.reply_text(f"تم تعديل تفاصيل {cd}");await show(u,cd);return
  if st["step"]=="wait_price":d["states"][uid]={"step":"wait_owner","details":st["details"],"photo":st.get("photo"),"price":text};save(d);await u.message.reply_text("تمام، هسي ارسل يوزر المالك @...");return
  if st["step"]=="wait_owner":
   cd2=code(d["next_index"]);d["next_index"]+=1;d["accounts"][cd2]={"details":st["details"],"price":st["price"],"owner":text,"photo":st.get("photo"),"status":"avail","created":datetime.now().isoformat()};d["states"].pop(uid);save(d);await u.message.reply_text(f"✅ حفظتو\n\n1- الرمز: {cd2}\n2- التفاصيل:\n{st['details']}\n3- السعر: {st['price']}\n4- اليوزر: {text}");return
 ph=u.message.photo[-1].file_id if u.message.photo else None
 if ph or text:
  lines=[l.strip() for l in text.split("\n") if l.strip()]
  if ph and len(text)>20 and len(lines)>=3 and "@" in lines[-1]:
   det="\n".join(lines[:-2]);pr=lines[-2];ow=lines[-1];cd2=code(d["next_index"]);d["next_index
