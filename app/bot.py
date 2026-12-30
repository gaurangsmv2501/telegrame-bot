import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from app.config import BOT_TOKEN, BOT_NAME, ADMIN_IDS
from app import db

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
sessions = {}

class QuestionForm(StatesGroup):
    question = State()
    a = State()
    b = State()
    c = State()
    d = State()
    correct = State()
    explanation = State()

def admin(uid):
    return uid in ADMIN_IDS

@dp.message(CommandStart())
async def start(m: Message):
    await db.register_student(m.from_user)
    kb = InlineKeyboardBuilder()
    kb.button(text="📚 વિષયો પસંદ કરો", callback_data="subjects")
    kb.adjust(1)
    await m.answer(f"નમસ્તે {m.from_user.first_name}! 🙏\n{BOT_NAME} માં સ્વાગત છે. Practice અને Exam બંને ઉપલબ્ધ છે.", reply_markup=kb.as_markup())

@dp.message(Command("subjects"))
async def subjects_cmd(m: Message):
    await db.register_student(m.from_user)
    await show_subjects(m)

async def show_subjects(m):
    kb = InlineKeyboardBuilder()
    for s in await db.subjects():
        kb.button(text=s["name"], callback_data=f"sub:{s['id']}")
    kb.adjust(1)
    await m.answer("વિષય પસંદ કરો:", reply_markup=kb.as_markup())

@dp.callback_query(F.data == "subjects")
async def subjects_cb(c: CallbackQuery):
    await show_subjects(c.message)
    await c.answer()

@dp.callback_query(F.data.startswith("sub:"))
async def subject_cb(c: CallbackQuery):
    kb = InlineKeyboardBuilder()
    for t in await db.topics(int(c.data.split(":")[1])):
        kb.button(text=t["name"], callback_data=f"topic:{t['id']}")
    kb.adjust(1)
    await c.message.answer("વિભાગ પસંદ કરો:", reply_markup=kb.as_markup())
    await c.answer()

@dp.callback_query(F.data.startswith("topic:"))
async def topic_cb(c: CallbackQuery):
    tid = int(c.data.split(":")[1])
    kb = InlineKeyboardBuilder()
    kb.button(text="📖 Practice Mode", callback_data=f"mode:practice:{tid}")
    kb.button(text="⏱ Exam Mode", callback_data=f"mode:exam:{tid}")
    kb.adjust(1)
    await c.message.answer("Quiz mode પસંદ કરો:", reply_markup=kb.as_markup())
    await c.answer()

async def send_question(chat_id, uid):
    s = sessions[uid]
    q = s["questions"][s["index"]]
    kb = InlineKeyboardBuilder()
    for i, opt in enumerate([q["option_a"],q["option_b"],q["option_c"],q["option_d"]]):
        kb.button(text=f"{'ABCD'[i]}. {opt[:48]}", callback_data=f"answer:{i}")
    kb.adjust(1)
    await bot.send_message(chat_id, f"પ્રશ્ન {s['index']+1}/{len(s['questions'])}\n\n{q['question_text']}", reply_markup=kb.as_markup())

@dp.callback_query(F.data.startswith("mode:"))
async def mode_cb(c: CallbackQuery):
    _, mode, tid = c.data.split(":")
    qs = await db.questions(int(tid), 10)
    if not qs:
        await c.message.answer("આ વિભાગમાં પ્રશ્નો ઉપલબ્ધ નથી. Admin દ્વારા પ્રશ્નો ઉમેરાયા પછી ફરી પ્રયાસ કરો.")
        return await c.answer()
    sessions[c.from_user.id] = {"mode":mode,"topic":int(tid),"questions":qs,"index":0,"score":0}
    await c.message.answer(f"{mode.upper()} શરૂ. કુલ પ્રશ્નો: {len(qs)}")
    await send_question(c.message.chat.id, c.from_user.id)
    await c.answer()

@dp.callback_query(F.data.startswith("answer:"))
async def answer_cb(c: CallbackQuery):
    s = sessions.get(c.from_user.id)
    if not s:
        return await c.answer("Quiz session મળ્યું નથી. /subjects થી ફરી શરૂ કરો.", show_alert=True)
    q = s["questions"][s["index"]]
    chosen = "ABCD"[int(c.data.split(":")[1])]
    right = q["correct_option"]
    if chosen == right:
        s["score"] += 1
    if s["mode"] == "practice":
        explanation = q["explanation"] or ""
        await c.message.answer(("✅ સાચો જવાબ!" if chosen == right else f"❌ સાચો જવાબ: {right}") + (f"\nસમજૂતી: {explanation}" if explanation else ""))
    s["index"] += 1
    if s["index"] == len(s["questions"]):
        total, score = len(s["questions"]), s["score"]
        await db.save_result(c.from_user.id, s["topic"], s["mode"], total, score)
        await c.message.answer(f"🏁 Quiz પૂર્ણ!\nMode: {s['mode']}\nScore: {score}/{total}\nPercentage: {score/total*100:.1f}%")
        sessions.pop(c.from_user.id, None)
    else:
        await send_question(c.message.chat.id, c.from_user.id)
    await c.answer()

@dp.message(Command("adminhelp"))
async def admin_help(m: Message):
    if not admin(m.from_user.id):
        return await m.answer("આ command માત્ર Admin માટે છે.")
    await m.answer("Admin commands:\n/stats\n/addquestion")

@dp.message(Command("stats"))
async def stats_cmd(m: Message):
    if not admin(m.from_user.id):
        return await m.answer("આ command માત્ર Admin માટે છે.")
    a,b,c = await db.stats()
    await m.answer(f"Students: {a}\nQuestions: {b}\nAttempts: {c}")

@dp.message(Command("addquestion"))
async def add_start(m: Message, state: FSMContext):
    if not admin(m.from_user.id):
        return await m.answer("આ command માત્ર Admin માટે છે.")
    kb = InlineKeyboardBuilder()
    for s in await db.subjects():
        kb.button(text=s["name"], callback_data=f"adm-sub:{s['id']}")
    kb.adjust(1)
    await state.clear()
    await m.answer("Subject પસંદ કરો:", reply_markup=kb.as_markup())

@dp.callback_query(F.data.startswith("adm-sub:"))
async def add_subject(c: CallbackQuery):
    if not admin(c.from_user.id):
        return await c.answer("Not allowed", show_alert=True)
    kb = InlineKeyboardBuilder()
    for t in await db.topics(int(c.data.split(":")[1])):
        kb.button(text=t["name"], callback_data=f"adm-topic:{t['id']}")
    kb.adjust(1)
    await c.message.answer("Topic પસંદ કરો:", reply_markup=kb.as_markup())
    await c.answer()

@dp.callback_query(F.data.startswith("adm-topic:"))
async def add_topic(c: CallbackQuery, state: FSMContext):
    if not admin(c.from_user.id):
        return await c.answer("Not allowed", show_alert=True)
    await state.update_data(topic_id=int(c.data.split(":")[1]))
    await state.set_state(QuestionForm.question)
    await c.message.answer("પ્રશ્ન લખો:")
    await c.answer()

@dp.message(QuestionForm.question)
async def form_q(m: Message, state: FSMContext):
    await state.update_data(question=m.text); await state.set_state(QuestionForm.a); await m.answer("Option A લખો:")
@dp.message(QuestionForm.a)
async def form_a(m: Message, state: FSMContext):
    await state.update_data(a=m.text); await state.set_state(QuestionForm.b); await m.answer("Option B લખો:")
@dp.message(QuestionForm.b)
async def form_b(m: Message, state: FSMContext):
    await state.update_data(b=m.text); await state.set_state(QuestionForm.c); await m.answer("Option C લખો:")
@dp.message(QuestionForm.c)
async def form_c(m: Message, state: FSMContext):
    await state.update_data(c=m.text); await state.set_state(QuestionForm.d); await m.answer("Option D લખો:")
@dp.message(QuestionForm.d)
async def form_d(m: Message, state: FSMContext):
    await state.update_data(d=m.text); await state.set_state(QuestionForm.correct); await m.answer("સાચો જવાબ A, B, C અથવા D લખો:")
@dp.message(QuestionForm.correct)
async def form_correct(m: Message, state: FSMContext):
    v=m.text.strip().upper()
    if v not in ("A","B","C","D"):
        return await m.answer("A, B, C અથવા D માંથી એક લખો.")
    await state.update_data(correct=v); await state.set_state(QuestionForm.explanation); await m.answer("સમજૂતી લખો (ન હોય તો -):")
@dp.message(QuestionForm.explanation)
async def form_explain(m: Message, state: FSMContext):
    d=await state.get_data()
    qid=await db.add_question(d["topic_id"],d["question"],[d["a"],d["b"],d["c"],d["d"]],d["correct"],"" if m.text.strip()=="-" else m.text.strip())
    await state.clear()
    await m.answer(f"✅ પ્રશ્ન ઉમેરાયો. ID: {qid}")

async def main():
    await db.connect()
    try:
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
