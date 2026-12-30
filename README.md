# Education Quiz Pro — Version 2

Configured: single admin, public student access, Practice + Exam modes.

## Setup
1. Create a bot using https://t.me/BotFather.
2. Copy `.env.example` to `.env`.
3. Add BOT_TOKEN, DATABASE_URL and your numeric Telegram ID.
4. Install: `pip install -r requirements.txt`
5. Apply schema: `psql "$DATABASE_URL" -f database/schema.sql`
6. Run: `python -m app.bot`

## Admin commands
- `/adminhelp`
- `/stats`
- `/addquestion` — guided question creation

Public users can register with `/start`, select a Darshan subject and topic, and take a practice or exam quiz. Practice shows answer feedback immediately; exam shows the score at the end.

This is a development build. The exam timer, full answer-history screen, secure web admin login, deployment and operational hardening remain next milestones. Never share or commit `.env`.
