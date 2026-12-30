import asyncpg
from app.config import DATABASE_URL
from app.catalog import SUBJECTS

pool = None

async def connect():
    global pool
    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    async with pool.acquire() as con:
        for subject, topics in SUBJECTS.items():
            sid = await con.fetchval(
                "INSERT INTO subjects(name) VALUES($1) ON CONFLICT(name) DO UPDATE SET name=EXCLUDED.name RETURNING id", subject)
            for topic in topics:
                await con.execute(
                    "INSERT INTO topics(subject_id,name) VALUES($1,$2) ON CONFLICT(subject_id,name) DO NOTHING", sid, topic)

async def close():
    if pool:
        await pool.close()

async def register_student(user):
    async with pool.acquire() as con:
        await con.execute(
            "INSERT INTO students(telegram_id,full_name,username) VALUES($1,$2,$3) ON CONFLICT(telegram_id) DO UPDATE SET full_name=EXCLUDED.full_name,username=EXCLUDED.username",
            user.id, user.full_name, user.username)

async def subjects():
    async with pool.acquire() as con:
        return await con.fetch("SELECT id,name FROM subjects WHERE is_active=TRUE ORDER BY id")

async def topics(subject_id):
    async with pool.acquire() as con:
        return await con.fetch("SELECT id,name FROM topics WHERE subject_id=$1 ORDER BY id", subject_id)

async def questions(topic_id, limit=10):
    async with pool.acquire() as con:
        return await con.fetch("SELECT id,question_text,option_a,option_b,option_c,option_d,correct_option,explanation FROM questions WHERE topic_id=$1 AND is_active=TRUE ORDER BY id LIMIT $2", topic_id, limit)

async def add_question(topic_id, question, options, correct, explanation):
    async with pool.acquire() as con:
        return await con.fetchval(
            "INSERT INTO questions(topic_id,question_text,option_a,option_b,option_c,option_d,correct_option,explanation) VALUES($1,$2,$3,$4,$5,$6,$7,$8) RETURNING id",
            topic_id, question, *options, correct, explanation)

async def save_result(user_id, topic_id, mode, total, score):
    async with pool.acquire() as con:
        student_id = await con.fetchval("SELECT id FROM students WHERE telegram_id=$1", user_id)
        await con.execute(
            "INSERT INTO quiz_attempts(student_id,topic_id,mode,submitted_at,total_questions,score,status) VALUES($1,$2,$3,NOW(),$4,$5,'completed')",
            student_id, topic_id, mode, total, score)

async def stats():
    async with pool.acquire() as con:
        return (
            await con.fetchval("SELECT COUNT(*) FROM students"),
            await con.fetchval("SELECT COUNT(*) FROM questions WHERE is_active=TRUE"),
            await con.fetchval("SELECT COUNT(*) FROM quiz_attempts"))
