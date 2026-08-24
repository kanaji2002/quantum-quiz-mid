import os
import random
import sqlite3
from datetime import datetime
from urllib.parse import urlparse

import yaml
from flask import Flask, g, redirect, render_template, request, session, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "quiz.db")

app = Flask(__name__)
app.secret_key = os.environ.get("QUIZ_SECRET_KEY", "local-only-secret-not-for-distribution")

LANGS = ["ja", "en", "th"]
LANG_LABELS = {"ja": "日本語", "en": "English", "th": "ไทย"}

UI_STRINGS = {
    "ja": {
        "nav_home": "ホーム",
        "nav_history": "間違い履歴",
        "footer": "Programming Quantum Computers 個人学習用クイズ（非配布）",
        "home_title": "Programming Quantum Computers 章別クイズ",
        "home_lead": "章を選んで挑戦しましょう。間違えた問題は自動でDBに記録され、「間違い履歴」から復習できます。",
        "all_chapters": "全章",
        "all_chapters_sub": "まとめて出題",
        "start_btn": "クイズ開始",
        "questions_count": "{n}問",
        "progress": "問題 {cur} / {total}",
        "score_inline": "正解数 {n}",
        "correct_title": "正解です！",
        "wrong_title": "不正解です",
        "next_btn": "次の問題へ",
        "answer_btn": "回答する",
        "result_title": "結果",
        "score_big": "{score} / {total} 問正解",
        "wrong_section": "間違えた問題（{n}問）",
        "correct_answer_prefix": "正解: ",
        "all_correct": "全問正解です！お見事。",
        "back_home": "ホームに戻る",
        "history_title": "間違い履歴",
        "history_lead": "これまでにDBへ記録された間違い回答の集計です。回数が多い問題ほど要復習です。",
        "clear_history": "履歴をすべてクリア",
        "clear_confirm": "履歴を全て削除しますか？この操作は元に戻せません。",
        "th_chapter": "章",
        "th_question": "問題",
        "th_misscount": "間違えた回数",
        "th_last": "最終",
        "no_history": "まだ間違えた問題はありません。",
        "no_answer": "(未回答)",
    },
    "en": {
        "nav_home": "Home",
        "nav_history": "Mistake History",
        "footer": "Programming Quantum Computers — personal study quiz (not for distribution)",
        "home_title": "Programming Quantum Computers — Chapter Quiz",
        "home_lead": 'Pick a chapter to get started. Wrong answers are automatically logged, and you can review them under "Mistake History."',
        "all_chapters": "All Chapters",
        "all_chapters_sub": "Mixed quiz",
        "start_btn": "Start Quiz",
        "questions_count": "{n} questions",
        "progress": "Question {cur} / {total}",
        "score_inline": "Correct: {n}",
        "correct_title": "Correct!",
        "wrong_title": "Incorrect",
        "next_btn": "Next Question",
        "answer_btn": "Submit Answer",
        "result_title": "Results",
        "score_big": "{score} / {total} correct",
        "wrong_section": "Missed Questions ({n})",
        "correct_answer_prefix": "Correct answer: ",
        "all_correct": "Perfect score! Well done.",
        "back_home": "Back to Home",
        "history_title": "Mistake History",
        "history_lead": "A tally of wrong answers logged in the database. Questions missed more often need more review.",
        "clear_history": "Clear All History",
        "clear_confirm": "Delete all history? This cannot be undone.",
        "th_chapter": "Chapter",
        "th_question": "Question",
        "th_misscount": "Times Missed",
        "th_last": "Last Missed",
        "no_history": "No mistakes recorded yet.",
        "no_answer": "(No answer)",
    },
    "th": {
        "nav_home": "หน้าแรก",
        "nav_history": "ประวัติข้อผิดพลาด",
        "footer": "แบบทดสอบ Programming Quantum Computers สำหรับใช้ส่วนตัว (ไม่เผยแพร่)",
        "home_title": "แบบทดสอบรายบทของ Programming Quantum Computers",
        "home_lead": 'เลือกบทที่ต้องการแล้วเริ่มทำแบบทดสอบ คำตอบที่ผิดจะถูกบันทึกลงฐานข้อมูลโดยอัตโนมัติ และสามารถทบทวนได้ที่ "ประวัติข้อผิดพลาด"',
        "all_chapters": "ทุกบท",
        "all_chapters_sub": "รวมทุกบท",
        "start_btn": "เริ่มทำแบบทดสอบ",
        "questions_count": "{n} ข้อ",
        "progress": "ข้อที่ {cur} / {total}",
        "score_inline": "ตอบถูก {n} ข้อ",
        "correct_title": "ถูกต้อง!",
        "wrong_title": "ไม่ถูกต้อง",
        "next_btn": "ข้อถัดไป",
        "answer_btn": "ส่งคำตอบ",
        "result_title": "ผลลัพธ์",
        "score_big": "ถูก {score} / {total} ข้อ",
        "wrong_section": "ข้อที่ตอบผิด ({n} ข้อ)",
        "correct_answer_prefix": "คำตอบที่ถูกต้อง: ",
        "all_correct": "ตอบถูกทุกข้อ เยี่ยมมาก!",
        "back_home": "กลับหน้าแรก",
        "history_title": "ประวัติข้อผิดพลาด",
        "history_lead": "สรุปคำตอบที่ผิดซึ่งถูกบันทึกไว้ในฐานข้อมูล ข้อที่ผิดบ่อยควรทบทวนเพิ่มเติม",
        "clear_history": "ล้างประวัติทั้งหมด",
        "clear_confirm": "ต้องการลบประวัติทั้งหมดหรือไม่? การกระทำนี้ไม่สามารถย้อนกลับได้",
        "th_chapter": "บท",
        "th_question": "คำถาม",
        "th_misscount": "จำนวนครั้งที่ตอบผิด",
        "th_last": "ล่าสุด",
        "no_history": "ยังไม่มีข้อผิดพลาดที่บันทึกไว้",
        "no_answer": "(ไม่ได้ตอบ)",
    },
}

CHAPTER_LABEL_FMT = {"ja": "第{n}章", "en": "Chapter {n}", "th": "บทที่ {n}"}


def get_lang():
    lang = session.get("lang", "ja")
    return lang if lang in LANGS else "ja"


def translate(key, lang, **kwargs):
    s = UI_STRINGS.get(lang, UI_STRINGS["ja"]).get(key, UI_STRINGS["ja"].get(key, key))
    return s.format(**kwargs) if kwargs else s


def chapter_label(cid, lang):
    fmt = CHAPTER_LABEL_FMT.get(lang, CHAPTER_LABEL_FMT["ja"])
    return fmt.format(n=cid)


@app.context_processor
def inject_i18n():
    lang = get_lang()
    return dict(
        t=lambda key, **kw: translate(key, lang, **kw),
        chapter_label=lambda cid: chapter_label(cid, lang),
        lang=lang,
        LANGS=LANGS,
        LANG_LABELS=LANG_LABELS,
    )


def load_chapters():
    chapters = {}
    for fname in sorted(os.listdir(DATA_DIR)):
        if not fname.endswith(".yaml"):
            continue
        with open(os.path.join(DATA_DIR, fname), encoding="utf-8") as f:
            d = yaml.safe_load(f)
        chapters[d["chapter"]] = d
    return dict(sorted(chapters.items(), key=lambda kv: int(kv[0])))


CHAPTERS = load_chapters()
QUESTIONS_BY_ID = {}
for ch in CHAPTERS.values():
    for q in ch["questions"]:
        QUESTIONS_BY_ID[q["id"]] = {**q, "chapter": ch["chapter"]}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS wrong_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT NOT NULL,
            chapter TEXT NOT NULL,
            question_text TEXT NOT NULL,
            chosen_option TEXT NOT NULL,
            correct_option TEXT NOT NULL,
            answered_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def shuffled_options(q, seed, lang):
    opts_src = q["options"][lang]
    order = list(range(len(opts_src)))
    random.Random(f"{seed}-{q['id']}").shuffle(order)
    options = [opts_src[i] for i in order]
    correct_pos = order.index(q["answer_index"])
    return options, correct_pos


@app.route("/lang/<code>")
def set_lang(code):
    if code in LANGS:
        session["lang"] = code
    ref = request.referrer
    target = urlparse(ref).path if ref else None
    return redirect(target or url_for("index"))


@app.route("/")
def index():
    counts = {cid: len(c["questions"]) for cid, c in CHAPTERS.items()}
    return render_template("index.html", chapters=CHAPTERS, counts=counts)


@app.route("/start", methods=["POST"])
def start():
    choice = request.form.get("chapter", "all")
    if choice == "all" or choice not in CHAPTERS:
        ids = list(QUESTIONS_BY_ID.keys())
        choice = "all"
    else:
        ids = [q["id"] for q in CHAPTERS[choice]["questions"]]
    session["quiz"] = {
        "question_ids": ids,
        "index": 0,
        "score": 0,
        "wrong_ids": [],
        "seed": random.randint(0, 10**9),
        "chapter_choice": choice,
    }
    return redirect(url_for("quiz"))


@app.route("/quiz")
def quiz():
    quiz_state = session.get("quiz")
    if not quiz_state:
        return redirect(url_for("index"))
    lang = get_lang()
    idx = quiz_state["index"]
    ids = quiz_state["question_ids"]
    if idx >= len(ids):
        return redirect(url_for("result"))
    q = QUESTIONS_BY_ID[ids[idx]]
    options, _correct_pos = shuffled_options(q, quiz_state["seed"], lang)
    return render_template(
        "quiz.html",
        q=q,
        options=options,
        feedback=None,
        progress=(idx + 1, len(ids)),
        score=quiz_state["score"],
    )


@app.route("/answer", methods=["POST"])
def answer():
    quiz_state = session.get("quiz")
    if not quiz_state:
        return redirect(url_for("index"))
    lang = get_lang()
    idx = quiz_state["index"]
    ids = quiz_state["question_ids"]
    if idx >= len(ids):
        return redirect(url_for("result"))
    q = QUESTIONS_BY_ID[ids[idx]]
    options, correct_pos = shuffled_options(q, quiz_state["seed"], lang)

    selected_raw = request.form.get("option")
    selected_pos = int(selected_raw) if selected_raw is not None else -1
    is_correct = selected_pos == correct_pos

    if is_correct:
        quiz_state["score"] += 1
    else:
        quiz_state["wrong_ids"].append(q["id"])
        chosen_text = (
            options[selected_pos] if 0 <= selected_pos < len(options) else translate("no_answer", lang)
        )
        db = get_db()
        db.execute(
            """INSERT INTO wrong_answers
               (question_id, chapter, question_text, chosen_option, correct_option, answered_at)
               VALUES (?,?,?,?,?,?)""",
            (
                q["id"],
                q["chapter"],
                q["question"][lang],
                chosen_text,
                options[correct_pos],
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        db.commit()

    quiz_state["last_result"] = {
        "correct": is_correct,
        "correct_pos": correct_pos,
        "selected_pos": selected_pos,
        "explanation": q.get("explanation", {}).get(lang, ""),
    }
    session["quiz"] = quiz_state

    return render_template(
        "quiz.html",
        q=q,
        options=options,
        feedback=quiz_state["last_result"],
        progress=(idx + 1, len(ids)),
        score=quiz_state["score"],
    )


@app.route("/next", methods=["POST"])
def next_question():
    quiz_state = session.get("quiz")
    if not quiz_state:
        return redirect(url_for("index"))
    quiz_state["index"] += 1
    session["quiz"] = quiz_state
    return redirect(url_for("quiz"))


@app.route("/result")
def result():
    quiz_state = session.get("quiz")
    if not quiz_state:
        return redirect(url_for("index"))
    lang = get_lang()
    total = len(quiz_state["question_ids"])
    score = quiz_state["score"]
    wrong_qs = [QUESTIONS_BY_ID[i] for i in quiz_state["wrong_ids"]]
    choice = quiz_state.get("chapter_choice", "all")
    if choice in CHAPTERS:
        chapter_display = f"{chapter_label(choice, lang)} {CHAPTERS[choice]['title'][lang]}"
    else:
        chapter_display = f"{translate('all_chapters', lang)} {translate('all_chapters_sub', lang)}"
    session.pop("quiz", None)
    return render_template(
        "result.html", total=total, score=score, wrong_qs=wrong_qs, chapter_display=chapter_display
    )


@app.route("/history")
def history():
    db = get_db()
    rows = db.execute(
        """SELECT question_id, chapter, question_text, COUNT(*) AS miss_count,
                  MAX(answered_at) AS last_missed
           FROM wrong_answers
           GROUP BY question_id
           ORDER BY miss_count DESC, last_missed DESC"""
    ).fetchall()
    return render_template("history.html", rows=rows)


@app.route("/history/clear", methods=["POST"])
def clear_history():
    db = get_db()
    db.execute("DELETE FROM wrong_answers")
    db.commit()
    return redirect(url_for("history"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
