CREATE TABLE IF NOT EXISTS students (
 id BIGSERIAL PRIMARY KEY, telegram_id BIGINT UNIQUE NOT NULL,
 full_name TEXT, username TEXT, joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS subjects (
 id BIGSERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL, is_active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE IF NOT EXISTS topics (
 id BIGSERIAL PRIMARY KEY, subject_id BIGINT NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
 name TEXT NOT NULL, UNIQUE(subject_id,name)
);
CREATE TABLE IF NOT EXISTS questions (
 id BIGSERIAL PRIMARY KEY, topic_id BIGINT NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
 question_text TEXT NOT NULL, option_a TEXT NOT NULL, option_b TEXT NOT NULL,
 option_c TEXT NOT NULL, option_d TEXT NOT NULL,
 correct_option CHAR(1) NOT NULL CHECK(correct_option IN ('A','B','C','D')),
 explanation TEXT, is_active BOOLEAN NOT NULL DEFAULT TRUE, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS quiz_attempts (
 id BIGSERIAL PRIMARY KEY, student_id BIGINT NOT NULL REFERENCES students(id),
 topic_id BIGINT REFERENCES topics(id), mode TEXT NOT NULL DEFAULT 'practice',
 started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), submitted_at TIMESTAMPTZ,
 score NUMERIC(8,2) NOT NULL DEFAULT 0, total_questions INTEGER NOT NULL DEFAULT 0,
 status TEXT NOT NULL DEFAULT 'completed'
);
INSERT INTO subjects(name) VALUES
('સાંખ્ય દર્શન'),('યોગ દર્શન'),('ન્યાય દર્શન'),('વૈશેષિક દર્શન'),
('ચાર્વાક દર્શન'),('જૈન દર્શન'),('બૌદ્ધ દર્શન'),('પૂર્વમીમાંસા'),('ઉત્તરમીમાંસા')
ON CONFLICT(name) DO NOTHING;
