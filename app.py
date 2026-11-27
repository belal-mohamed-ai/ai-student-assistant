"""AI Student Assistant - Ebda3 Task 360. Run: streamlit run app.py"""
import streamlit as st

import prompts as P
from llm import LLMError, generate, get_config

st.set_page_config(page_title="AI Student Assistant", page_icon="🎓", layout="centered")

UI = {
    "en": {
        "title": "AI Student Assistant",
        "sub": "Your study helper: explain, summarize, quiz and plan.",
        "lang": "Language / اللغة",
        "level": "Student level",
        "go": "Generate",
        "wait": "Thinking...",
        "empty": "Please fill in the required field first.",
        "nokey": "The app has no API key yet. Add LLM_API_KEY to the .env file or to Streamlit secrets (see README).",
        "err": "Could not get an answer from the AI service. Try again in a moment.",
        "count": "Number of questions",
        "diff": "Difficulty",
        "diffs": ["Easy", "Medium", "Hard"],
        "subject": "Subject (optional)",
        "result": "Answer",
        "tabs": ["💡 Explain", "📝 Summarize", "❓ MCQ", "✅ True/False", "📅 Revision plan", "📖 Terms"],
        "explain_in": "Concept to explain", "explain_ph": "e.g. Photosynthesis, Newton's second law",
        "sum_in": "Paste the lesson text", "sum_len": "Summary length", "sum_lens": ["Short", "Medium", "Detailed"],
        "q_in": "Topic or lesson text", "q_ph": "e.g. The water cycle",
        "plan_in": "Subjects / lessons (one per line)", "days": "Days available", "hours": "Study hours per day",
        "notes": "Exam date or notes (optional)",
        "terms_in": "Difficult terms (one per line, max 8)",
        "privacy": "⚠️ Do not enter personal data.",
    },
    "ar": {
        "title": "مساعد الطالب بالذكاء الاصطناعي",
        "sub": "مساعدك في المذاكرة: شرح، تلخيص، اختبارات وخطة مراجعة.",
        "lang": "Language / اللغة",
        "level": "المرحلة الدراسية",
        "go": "ابدأ",
        "wait": "جاري التفكير...",
        "empty": "من فضلك املأ الخانة المطلوبة أولاً.",
        "nokey": "التطبيق لا يحتوي على مفتاح API بعد. أضف LLM_API_KEY في ملف .env أو في Streamlit secrets (راجع README).",
        "err": "تعذر الحصول على إجابة من خدمة الذكاء الاصطناعي. حاول مرة أخرى بعد قليل.",
        "count": "عدد الأسئلة",
        "diff": "مستوى الصعوبة",
        "diffs": ["سهل", "متوسط", "صعب"],
        "subject": "المادة (اختياري)",
        "result": "الإجابة",
        "tabs": ["💡 اشرح", "📝 لخّص", "❓ اختيار من متعدد", "✅ صح أو خطأ", "📅 خطة مراجعة", "📖 مصطلحات"],
        "explain_in": "المفهوم المطلوب شرحه", "explain_ph": "مثال: البناء الضوئي، قانون نيوتن الثاني",
        "sum_in": "ألصق نص الدرس", "sum_len": "طول الملخص", "sum_lens": ["قصير", "متوسط", "مفصل"],
        "q_in": "الموضوع أو نص الدرس", "q_ph": "مثال: دورة الماء في الطبيعة",
        "plan_in": "المواد / الدروس (واحد في كل سطر)", "days": "عدد الأيام المتاحة", "hours": "ساعات المذاكرة يومياً",
        "notes": "موعد الامتحان أو ملاحظات (اختياري)",
        "terms_in": "المصطلحات الصعبة (واحد في كل سطر، حد أقصى 8)",
        "privacy": "⚠️ لا تدخل بيانات شخصية.",
    },
}
EN_VALUES = {  # prompts are written in English; map UI choices to English values
    "diffs": ["Easy", "Medium", "Hard"],
    "lens": ["Short (about 5 lines)", "Medium (about 10 lines)", "Detailed (about 20 lines)"],
}

lang_choice = st.sidebar.radio(UI["en"]["lang"], ["العربية", "English"], index=0)
L = "ar" if lang_choice == "العربية" else "en"
T = UI[L]
if L == "ar":
    st.markdown("<style>.stApp,.stMarkdown,label,textarea,input{direction:rtl;text-align:right}</style>",
                unsafe_allow_html=True)

st.title(T["title"])
st.caption(T["sub"])
st.info(P.DISCLAIMER[L])
level = st.sidebar.selectbox(T["level"], P.LEVELS[L])
st.sidebar.warning(T["privacy"])
if not get_config()["key"]:
    st.sidebar.error(T["nokey"])


def run(feature, required, **fields):
    """Validate, call the model, show the answer."""
    if not required.strip():
        st.warning(T["empty"])
        return
    prompt = P.build_prompt(feature, L, level=level, **fields)
    try:
        with st.spinner(T["wait"]):
            answer = generate(P.SYSTEM_PROMPT, prompt)
    except LLMError as exc:
        st.error(T["nokey"] if str(exc) == "NO_KEY" else T["err"])
        return
    st.subheader(T["result"])
    st.markdown(answer)
    st.caption(P.DISCLAIMER[L])


tabs = st.tabs(T["tabs"])

with tabs[0]:
    topic = st.text_input(T["explain_in"], placeholder=T["explain_ph"], key="e1")
    subj = st.text_input(T["subject"], key="e2")
    if st.button(T["go"], key="b1"):
        run("explain", topic, topic=topic.strip(), subject=subj.strip())

with tabs[1]:
    text = st.text_area(T["sum_in"], height=220, key="s1")
    idx = st.select_slider(T["sum_len"], options=[0, 1, 2], value=1,
                           format_func=lambda i: T["sum_lens"][i], key="s2")
    if st.button(T["go"], key="b2"):
        run("summary", text, text=text.strip()[:12000], length=EN_VALUES["lens"][idx])

for tab, feat, key in ((tabs[2], "mcq", "m"), (tabs[3], "true_false", "t")):
    with tab:
        topic = st.text_area(T["q_in"], placeholder=T["q_ph"], height=140, key=key + "1")
        c1, c2 = st.columns(2)
        count = c1.slider(T["count"], 3, 10, 5, key=key + "2")
        d = c2.selectbox(T["diff"], range(3), format_func=lambda i: T["diffs"][i], key=key + "3")
        if st.button(T["go"], key="b" + key):
            run(feat, topic, topic=topic.strip()[:12000], count=count,
                difficulty=EN_VALUES["diffs"][d])

with tabs[4]:
    subjects = st.text_area(T["plan_in"], height=120, key="p1")
    c1, c2 = st.columns(2)
    days = c1.number_input(T["days"], 1, 60, 7, key="p2")
    hours = c2.number_input(T["hours"], 1.0, 12.0, 3.0, step=0.5, key="p3")
    notes = st.text_input(T["notes"], key="p4")
    if st.button(T["go"], key="b4"):
        run("plan", subjects, subjects=subjects.strip().replace("\n", "; "), days=int(days),
            hours=hours, notes=notes.strip() or "not specified")

with tabs[5]:
    terms = st.text_area(T["terms_in"], height=140, key="x1")
    subj = st.text_input(T["subject"], key="x2")
    if st.button(T["go"], key="b5"):
        run("terms", terms, terms=terms.strip()[:2000], subject=subj.strip())
