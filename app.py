import os
import json
import time
import io
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader, PdfWriter
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

st.set_page_config(
    page_title="Live MCQ Exam — Smart AI Exam Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

HISTORY_FILE = "exam_history.json"
ENV_FILE = ".env"

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_exam_result(record):
    history = load_history()
    history.insert(0, record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# ================= ACS Web App Style Pure Dark CSS =================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Hind+Siliguri:wght@400;500;600;700&display=swap');

#MainMenu, footer, header, [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none !important;}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {display: none !important;}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #0F1115 !important;
    color: #F3F4F6 !important;
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif !important;
}

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 2rem !important;
    max-width: 98% !important;
    padding-left: 1.2rem !important;
    padding-right: 1.2rem !important;
}

label, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, span, div {
    color: #F3F4F6;
}
.stCaption, small {
    color: #9CA3AF !important;
}

input, textarea, select,
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] {
    background-color: #1E222D !important;
    color: #FFFFFF !important;
    border: 1px solid #2E3446 !important;
    border-radius: 10px !important;
}
div[data-baseweb="select"] span, input::placeholder {
    color: #E5E7EB !important;
}
ul[role="listbox"], ul[role="listbox"] li {
    background-color: #181B22 !important;
    color: #FFFFFF !important;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: #181B22 !important;
    border: 2px dashed #3B82F6 !important;
    border-radius: 12px !important;
    padding: 18px 12px !important;
    color: #E5E7EB !important;
}
[data-testid="stFileUploaderDropzone"] button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    font-weight: 600 !important;
}

div.stButton > button:not([kind="primary"]) {
    background-color: #181B22 !important;
    color: #E5E7EB !important;
    border: 1px solid #2A2F3D !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 8px 14px !important;
    transition: all 0.2s ease !important;
}
div.stButton > button:not([kind="primary"]):hover {
    background-color: #222733 !important;
    color: #60A5FA !important;
    border-color: #3B82F6 !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #2563EB 0%, #4F46E5 50%, #7C3AED 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 28px !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 20px rgba(59, 130, 246, 0.35) !important;
}

.dark-navbar {
    background: #161920;
    border: 1px solid #262B38;
    border-radius: 14px;
    padding: 14px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}
.dark-brand {
    display: flex;
    align-items: center;
    gap: 14px;
}
.dark-logo {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
}
.dark-title {
    font-size: 20px;
    font-weight: 800;
    color: #FFFFFF !important;
}
.dark-sub {
    font-size: 12px;
    color: #9CA3AF !important;
}
.dark-profile {
    background: #1E2433;
    border: 1px solid #3B82F6;
    color: #93C5FD !important;
    padding: 7px 16px;
    border-radius: 25px;
    font-weight: 700;
    font-size: 14px;
}

.dark-hero {
    background: linear-gradient(110deg, #111827 0%, #1E293B 55%, #172554 100%);
    border: 1px solid #2A3447;
    border-radius: 16px;
    padding: 24px 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.dark-hero h1 {
    font-size: 30px !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    margin: 0 0 6px 0 !important;
}
.dark-hero h1 span {
    color: #38BDF8 !important;
}
.dark-hero p {
    font-size: 15px;
    color: #9CA3AF !important;
    margin: 0;
}
.dark-quote {
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.25);
    padding: 12px 20px;
    border-radius: 12px;
    color: #7DD3FC !important;
    font-weight: 700;
    font-style: italic;
    text-align: right;
}

.dark-panel {
    background: #161920;
    border: 1px solid #262B38;
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 16px;
}
.dark-ribbon {
    background: linear-gradient(90deg, #1D4ED8 0%, #2563EB 100%);
    color: #FFFFFF !important;
    font-size: 15px;
    font-weight: 700;
    padding: 8px 18px;
    border-radius: 10px;
    display: inline-block;
    margin-bottom: 16px;
}
.step-lbl {
    font-size: 14.5px;
    font-weight: 700;
    color: #F3F4F6 !important;
    margin-bottom: 8px;
}
.step-dot {
    background: #2563EB;
    color: #FFFFFF !important;
    padding: 2px 8px;
    border-radius: 50%;
    font-size: 12px;
    margin-right: 6px;
}
.dark-pill {
    background: #1E2433;
    border: 1px solid #2E3A54;
    color: #60A5FA !important;
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 13px;
    font-weight: 700;
    text-align: center;
    margin-top: 8px;
}

.side-dark-teal {
    background: linear-gradient(180deg, #132226 0%, #161920 100%);
    border: 1px solid #1E3A3F;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 16px;
}
.side-dark-teal h4 {
    color: #34D399 !important;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 10px;
}
.teal-row {
    color: #D1FAE5 !important;
    font-size: 13.5px;
    margin-bottom: 7px;
}
.side-dark-amber {
    background: linear-gradient(180deg, #241D13 0%, #161920 100%);
    border: 1px solid #42331D;
    border-radius: 16px;
    padding: 18px 20px;
}
.side-dark-amber h4 {
    color: #FBBF24 !important;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 10px;
}
.amber-row {
    color: #FEF3C7 !important;
    font-size: 13.5px;
    font-weight: 600;
    margin-bottom: 6px;
}

.dark-mini {
    background: #161920;
    border: 1px solid #262B38;
    border-radius: 14px;
    padding: 14px 10px;
    text-align: center;
    height: 112px;
}
.dark-mini-t {
    font-size: 13.5px;
    font-weight: 700;
    color: #F3F4F6 !important;
    margin-top: 6px;
}
.dark-mini-d {
    font-size: 11px;
    color: #9CA3AF !important;
}

.q-dark-card {
    background: #161920;
    border: 1px solid #2A3040;
    border-left: 5px solid #3B82F6;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 10px;
    color: #F9FAFB !important;
    font-size: 16px;
}

.dark-footer {
    background: #13161C;
    border: 1px solid #222632;
    color: #9CA3AF !important;
    padding: 14px 24px;
    border-radius: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 22px;
    font-size: 12.5px;
}
</style>
""", unsafe_allow_html=True)

class MCQItem(BaseModel):
    question: str = Field(description="The MCQ question text")
    options: list[str] = Field(description="Exactly 4 options")
    correct_index: int = Field(description="0-based index (0, 1, 2, or 3)")
    explanation: str = Field(description="Detailed step-by-step explanation")
    source_page: int = Field(description="Exact PDF page number")

class ExamSet(BaseModel):
    sufficient_info: bool = Field(description="False if selected pages lack readable content")
    message: str = Field(description="Status or error reason")
    mcqs: list[MCQItem]

for key, default in [
    ("active_tab", "Home"),
    ("exam_data", None),
    ("user_answers", {}),
    ("marked_review", set()),
    ("exam_submitted", False),
    ("start_time", None),
    ("duration_mins", 30),
]:
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown("""
<div class="dark-navbar">
    <div class="dark-brand">
        <div class="dark-logo">🎓</div>
        <div>
            <div class="dark-title">Live MCQ Exam</div>
            <div class="dark-sub">Study • Test • Excel</div>
        </div>
    </div>
    <div class="dark-profile">👤 Md Rakib</div>
</div>
""", unsafe_allow_html=True)

n1, n2, n3, n4, n5, _ = st.columns([1.2, 1.4, 1.5, 1.3, 1.2, 3.4])
with n1:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.active_tab = "Home"
        st.session_state.exam_data = None
        st.rerun()
with n2:
    if st.button("📋 My Exams", use_container_width=True):
        st.session_state.active_tab = "My Exams"
        st.rerun()
with n3:
    if st.button("🏆 Leaderboard", use_container_width=True):
        st.session_state.active_tab = "Leaderboard"
        st.rerun()
with n4:
    if st.button("📊 Results", use_container_width=True):
        st.session_state.active_tab = "Results"
        st.rerun()
with n5:
    if st.button("ℹ️ About", use_container_width=True):
        st.session_state.active_tab = "About"
        st.rerun()

st.markdown("""
<div class="dark-hero">
    <div>
        <h1>Smart <span>MCQ</span> Exam Platform</h1>
        <p>Upload PDF, Select Pages &amp; MCQs, Take Exam, Get Instant Result!</p>
    </div>
    <div class="dark-quote">Prepare Better...<br>Perform Better</div>
</div>
""", unsafe_allow_html=True)

api_key = os.getenv("GEMINI_API_KEY", "").strip()
if not api_key:
    st.warning("🔑 প্রথমবার সেটআপ: নিচে আপনার Gemini API Key (`AIzaSy...`) দিয়ে সেভ করুন।")
    kc1, kc2 = st.columns([4, 1])
    with kc1:
        nk = st.text_input("API Key", type="password", label_visibility="collapsed", placeholder="AIzaSy...")
    with kc2:
        if st.button("💾 Save Key", use_container_width=True) and nk:
            with open(ENV_FILE, "w", encoding="utf-8") as f:
                f.write(f"GEMINI_API_KEY={nk.strip()}\n")
            os.environ["GEMINI_API_KEY"] = nk.strip()
            st.rerun()
    st.stop()

client = genai.Client(api_key=api_key)

def slice_pdf(uploaded_file, start_p, end_p):
    reader = PdfReader(uploaded_file)
    writer = PdfWriter()
    for p in range(start_p - 1, end_p):
        writer.add_page(reader.pages[p])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()

def generate_mcqs(pdf_bytes, start_p, end_p, num_q, difficulty, language, topic):
    if "Easy" in difficulty:
        diff_rule = "EASY LEVEL: Create questions DIRECTLY from facts, formulas, and definitions explicitly in the PDF pages."
    elif "Medium" in difficulty:
        diff_rule = "MEDIUM LEVEL (Mixed): Half direct from PDF, half conceptual variations with NEW math numbers or NEW English sentences."
    else:
        diff_rule = "DIFFICULT / BCS STANDARD: Do NOT copy exact math numbers or lines. Create analytical BCS Preliminary standard questions with new values."

    prompt = f"""
    You are an expert Bangladesh Civil Service (BCS) examiner.
    Analyze the attached PDF slice (original pages {start_p} to {end_p}).
    Generate {num_q} unique Single-Answer MCQs in {language}.
    Focus Topic: {topic if topic else "All topics in selected pages"}.
    Rule: {diff_rule}
    Requirements: 4 distinct options, 1 correct answer (0-based index 0-3), clear step-by-step explanation, exact source_page ({start_p}-{end_p}).
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), prompt],
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=ExamSet, temperature=0.4),
    )
    return json.loads(response.text)

history = load_history()

if st.session_state.active_tab == "My Exams":
    st.markdown("### 📋 My Exams (পূর্ববর্তী সকল পরীক্ষার তালিকা)")
    if not history:
        st.info("এখনো কোনো পরীক্ষা দেওয়া হয়নি। **Home** পেজ থেকে PDF আপলোড করে প্রথম পরীক্ষা দিন!")
    else:
        for i, h in enumerate(history):
            with st.expander(f"#{i+1} | 📄 {h['pdf_name']} (Pages: {h['pages']}) — Score: {h['score']}/{h['total']} ({h['percentage']}%) | 🕒 {h['date']}"):
                st.write(f"**Difficulty:** {h['difficulty']} | **Correct:** {h['correct']} | **Wrong:** {h['incorrect']} | **Skipped:** {h['unanswered']}")
                if h.get("wrong_mcqs"):
                    if st.button(f"🎯 ভুল হওয়া {len(h['wrong_mcqs'])}টি প্রশ্ন নিয়ে আবার পরীক্ষা দিন", key=f"rw_{i}"):
                        st.session_state.exam_data = {
                            "mcqs": h["wrong_mcqs"],
                            "neg_marking": h.get("neg_marking", 0.5),
                            "difficulty": "Wrong-Answer Revision",
                            "pages": h["pages"],
                            "pdf_name": h["pdf_name"] + " (Revision)"
                        }
                        st.session_state.user_answers = {}
                        st.session_state.marked_review = set()
                        st.session_state.exam_submitted = False
                        st.session_state.start_time = time.time()
                        st.session_state.duration_mins = max(5, len(h["wrong_mcqs"]))
                        st.session_state.active_tab = "Home"
                        st.rerun()

elif st.session_state.active_tab == "Leaderboard":
    st.markdown("### 🏆 Leaderboard & Personal Best Rankings")
    if not history:
        st.info("লিডারবোর্ড দেখতে অন্তত একটি পরীক্ষা সম্পন্ন করুন।")
    else:
        for rank, item in enumerate(sorted(history, key=lambda x: x["percentage"], reverse=True)[:10], start=1):
            medal = "🥇" if rank == 1 else ("🥈" if rank == 2 else ("🥉" if rank == 3 else f"#{rank}"))
            st.markdown(f"""
            <div class="dark-panel" style="padding:14px 20px; margin-bottom:10px; display:flex; justify-content:space-between;">
                <div><b>{medal} Md Rakib</b> — 📄 {item['pdf_name']} (Pages {item['pages']})</div>
                <div style="color:#60A5FA; font-weight:800;">Score: {item['score']}/{item['total']} ({item['percentage']}%)</div>
            </div>
            """, unsafe_allow_html=True)

elif st.session_state.active_tab == "Results":
    st.markdown("### 📊 Overall Performance Analytics")
    if not history:
        st.info("এখনো কোনো রেজাল্ট রেকর্ড নেই।")
    else:
        tot_exams = len(history)
        avg_pct = round(sum(x["percentage"] for x in history) / tot_exams, 1)
        best_item = max(history, key=lambda x: x["percentage"])
        c1, c2, c3 = st.columns(3)
        c1.metric("মোট পরীক্ষা", f"{tot_exams} টি")
        c2.metric("সর্বোচ্চ সাফল্য", f"{best_item['score']}/{best_item['total']} ({best_item['percentage']}%)")
        c3.metric("গড় নম্বর (%)", f"{avg_pct}%")

elif st.session_state.active_tab == "About":
    st.markdown("""
    <div class="dark-panel">
        <h3>ℹ️ About Live MCQ Exam Platform</h3>
        <p>এটি বিসিএস (BCS) এবং প্রতিযোগিতামূলক পরীক্ষার প্রস্তুতির জন্য তৈরি একটি স্মার্ট AI-চালিত পরীক্ষা প্ল্যাটফর্ম।</p>
    </div>
    """, unsafe_allow_html=True)

else:
    if st.session_state.exam_data is None:
        left_col, right_col = st.columns([2.25, 1], gap="large")

        with left_col:
            st.markdown('<div class="dark-panel">', unsafe_allow_html=True)
            st.markdown('<div class="dark-ribbon">⚙️ Create Your Exam</div>', unsafe_allow_html=True)

            s1, s2, s3 = st.columns([1.25, 1.15, 0.95], gap="medium")
            with s1:
                st.markdown('<div class="step-lbl"><span class="step-dot">1</span> Upload PDF File</div>', unsafe_allow_html=True)
                uploaded_pdf = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")
                total_pages = 100
                pdf_name = "Study.pdf"
                if uploaded_pdf:
                    reader = PdfReader(uploaded_pdf)
                    total_pages = len(reader.pages)
                    pdf_name = uploaded_pdf.name
                    st.success(f"📄 {pdf_name[:22]}...")

            with s2:
                st.markdown('<div class="step-lbl"><span class="step-dot">2</span> Select Page Range</div>', unsafe_allow_html=True)
                p1, p2 = st.columns(2)
                with p1:
                    start_page = st.number_input("From Page", min_value=1, max_value=total_pages, value=1)
                with p2:
                    default_end = min(3, total_pages) if uploaded_pdf else 10
                    end_page = st.number_input("To Page", min_value=start_page, max_value=total_pages, value=max(start_page, default_end))
                selected_count = end_page - start_page + 1
                st.markdown(f'<div class="dark-pill">ℹ️ Total Pages: {selected_count} (of {total_pages})</div>', unsafe_allow_html=True)

            with s3:
                st.markdown('<div class="step-lbl"><span class="step-dot">3</span> Select MCQ Number</div>', unsafe_allow_html=True)
                mcq_opt = st.selectbox("MCQs", [10, 20, 30, 40, 50, 100], index=0, label_visibility="collapsed")
                st.caption("(10 – 100 MCQs)")

            st.markdown("<hr style='margin:16px 0; border-color:#262B38;'>", unsafe_allow_html=True)
            st.markdown("**⚙️ Additional Options** *(Optional)*")

            opt1, opt2, opt3, opt4 = st.columns([1.1, 1, 1.25, 1.1])
            with opt1:
                time_label = st.selectbox("⏱️ Exam Time", ["10 Minutes", "15 Minutes", "30 Minutes", "45 Minutes", "60 Minutes"], index=0)
                exam_minutes = int(time_label.split()[0])
            with opt2:
                neg_marking = st.selectbox("⛔ Negative Marking", [0.50, 0.25, 0.00], index=0)
            with opt3:
                difficulty = st.selectbox("📊 Difficulty Level", ["Medium (Mixed)", "Easy (Direct PDF)", "Difficult (BCS Std)"])
            with opt4:
                language = st.selectbox("🌐 Language", ["Bangla", "English"])

            topic = st.text_input("🎯 Specific Topic (Optional)", placeholder="ঐচ্ছিক: যেমন—লাভ-ক্ষতি, Preposition, সংবিধান...")

            st.write("")
            if st.button("▶ Generate Exam Now  →", type="primary", use_container_width=True):
                if not uploaded_pdf:
                    st.error("⚠️ অনুগ্রহ করে প্রথমে ১ নম্বর বক্সে একটি PDF ফাইল আপলোড করুন!")
                else:
                    with st.spinner("🤖 AI আপনার PDF বিশ্লেষণ করে প্রশ্ন তৈরি করছে..."):
                        try:
                            sliced = slice_pdf(uploaded_pdf, start_page, end_page)
                            res = generate_mcqs(sliced, start_page, end_page, mcq_opt, difficulty, language, topic)
                            if not res.get("sufficient_info", True) or len(res.get("mcqs", [])) == 0:
                                st.error(f"❌ পর্যাপ্ত তথ্য পাওয়া যায়নি: {res.get('message', 'অন্য পৃষ্ঠা দিন।')}")
                            else:
                                st.session_state.exam_data = {
                                    "mcqs": res["mcqs"],
                                    "neg_marking": neg_marking,
                                    "difficulty": difficulty,
                                    "pages": f"{start_page}-{end_page}",
                                    "pdf_name": pdf_name
                                }
                                st.session_state.user_answers = {}
                                st.session_state.marked_review = set()
                                st.session_state.exam_submitted = False
                                st.session_state.start_time = time.time()
                                st.session_state.duration_mins = exam_minutes
                                st.rerun()
                        except Exception as e:
                            st.error(f"এরর হয়েছে: {e}")

            st.markdown('</div>', unsafe_allow_html=True)

        with right_col:
            st.markdown(f"""
            <div class="side-dark-teal">
                <h4>⚡ What You'll Get?</h4>
                <div class="teal-row">✅ {mcq_opt} BCS Standard MCQs</div>
                <div class="teal-row">✅ From Selected PDF Pages</div>
                <div class="teal-row">✅ Live Exam with Timer</div>
                <div class="teal-row">✅ Instant Result &amp; Solution</div>
                <div class="teal-row">✅ Detailed Explanation</div>
            </div>
            """, unsafe_allow_html=True)

            tot_ex = len(history)
            if tot_ex > 0:
                best_rec = max(history, key=lambda x: x["score"])
                best_str = f"{best_rec['score']} / {best_rec['total']}"
                avg_sc = round(sum(x["score"] for x in history) / tot_ex, 1)
                avg_tot = round(sum(x["total"] for x in history) / tot_ex)
                avg_str = f"{avg_sc} / {avg_tot}"
            else:
                best_str = "0 / 0"
                avg_str = "0.0 / 0"

            st.markdown(f"""
            <div class="side-dark-amber">
                <h4>🏆 Your Progress</h4>
                <div class="amber-row">Total Exams &nbsp;&nbsp;&nbsp;: &nbsp;{tot_ex}</div>
                <div class="amber-row">Best Score &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: &nbsp;{best_str}</div>
                <div class="amber-row">Average Score : &nbsp;{avg_str}</div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        f1, f2, f3, f4, f5, f6 = st.columns(6, gap="small")
        cards_info = [
            (f1, "📄", "PDF to MCQ", "Smart Question Generation"),
            (f2, "⏱️", "Timed Exam", "Set Your Time"),
            (f3, "📊", "Live Result", "Get Score Instantly"),
            (f4, "🏆", "Leaderboard", "Check Your Rank"),
            (f5, "✅", "Detailed Solution", "Learn from Mistakes"),
            (f6, "🛡️", "BCS Standard", "Quality Questions"),
        ]
        for col_obj, icon, title, sub in cards_info:
            with col_obj:
                st.markdown(f"""
                <div class="dark-mini">
                    <div style="font-size:24px;">{icon}</div>
                    <div class="dark-mini-t">{title}</div>
                    <div class="dark-mini-d">{sub}</div>
                </div>
                """, unsafe_allow_html=True)

    elif not st.session_state.exam_submitted:
        mcqs = st.session_state.exam_data["mcqs"]
        total_q = len(mcqs)

        # প্রতি ১ সেকেন্ডে অটোমেটিক আপডেট হওয়া লাইভ টাইমার ও উত্তর গণনা
        @st.fragment(run_every=1)
        def live_exam_header():
            elapsed = int(time.time() - st.session_state.start_time)
            total_sec = st.session_state.duration_mins * 60
            rem = max(0, total_sec - elapsed)
            if rem == 0:
                st.session_state.exam_submitted = True
                st.session_state.time_taken = total_sec
                st.rerun()
            mins, secs = divmod(rem, 60)
            ans_cnt = sum(1 for i in range(total_q) if st.session_state.get(f"rad_{i}") is not None)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("⏱️ অবশিষ্ট সময়", f"{mins:02d}:{secs:02d}")
            m2.metric("📝 উত্তর দিয়েছেন", f"{ans_cnt} / {total_q}")
            m3.metric("🚩 রিভিউ মার্ক", f"{len(st.session_state.marked_review)}")
            m4.metric("➖ নেগেটিভ মার্ক", f"-{st.session_state.exam_data['neg_marking']}")
        live_exam_header()

        st.divider()
        for idx, q in enumerate(mcqs):
            is_marked = idx in st.session_state.marked_review
            badge = " <span style='color:#FBBF24; font-weight:700;'>🚩 [Marked]</span>" if is_marked else ""
            st.markdown(f"<div class='q-dark-card'><b>প্রশ্ন {idx+1}:</b> {q['question']}{badge}</div>", unsafe_allow_html=True)

            opts_labeled = [f"{chr(65+oi)}. {opt}" for oi, opt in enumerate(q["options"])]
            curr = st.session_state.user_answers.get(idx, None)
            sel = st.radio(f"q_{idx}", options=opts_labeled, index=curr, key=f"rad_{idx}", label_visibility="collapsed")
            if sel is not None:
                st.session_state.user_answers[idx] = opts_labeled.index(sel)

            b1, b2, _ = st.columns([1.5, 1.5, 5.5])
            with b1:
                if st.button("🚩 রিভিউ মার্ক" if not is_marked else "✅ আনমার্ক", key=f"mk_{idx}"):
                    if is_marked:
                        st.session_state.marked_review.remove(idx)
                    else:
                        st.session_state.marked_review.add(idx)
                    st.rerun()
            with b2:
                if curr is not None:
                    if st.button("🗑️ উত্তর মুছুন", key=f"cl_{idx}"):
                        del st.session_state.user_answers[idx]
                        st.rerun()
            st.write("")

        st.divider()
        final_ans_cnt = sum(1 for i in range(total_q) if st.session_state.get(f"rad_{i}") is not None)
        unans = total_q - final_ans_cnt
        if unans > 0:
            st.warning(f"⚠️ আপনি এখনো **{unans}টি** প্রশ্নের উত্তর দেননি।")
        ok_sub = st.checkbox("আমি নিশ্চিতভাবে পরীক্ষাটি সাবমিট করতে চাই।")
        if st.button("📩 চূড়ান্ত সাবমিট (Submit Exam)", type="primary", disabled=not ok_sub):
            st.session_state.exam_submitted = True
            st.session_state.time_taken = int(time.time() - st.session_state.start_time)
            st.session_state.result_saved = False
            st.rerun()

    else:
        mcqs = st.session_state.exam_data["mcqs"]
        neg_mark = st.session_state.exam_data["neg_marking"]
        total_q = len(mcqs)
        correct, incorrect, unanswered = 0, 0, 0
        wrong_list = []

        for idx, q in enumerate(mcqs):
            opts_labeled = [f"{chr(65+oi)}. {opt}" for oi, opt in enumerate(q["options"])]
            raw_sel = st.session_state.get(f"rad_{idx}")
            u_ans = opts_labeled.index(raw_sel) if raw_sel in opts_labeled else st.session_state.user_answers.get(idx, None)
            st.session_state.user_answers[idx] = u_ans

            if u_ans is None:
                unanswered += 1
            elif u_ans == q["correct_index"]:
                correct += 1
            else:
                incorrect += 1
                wrong_list.append(q)

        score = round(correct - (incorrect * neg_mark), 2)
        pct = round(max(0.0, (score / total_q) * 100), 2)
        t_mins, t_secs = divmod(st.session_state.get("time_taken", 0), 60)

        if not st.session_state.get("result_saved", False):
            save_exam_result({
                "pdf_name": st.session_state.exam_data.get("pdf_name", "Document.pdf"),
                "pages": st.session_state.exam_data.get("pages", "1-1"),
                "difficulty": st.session_state.exam_data.get("difficulty", "Medium"),
                "total": total_q,
                "score": score,
                "percentage": pct,
                "correct": correct,
                "incorrect": incorrect,
                "unanswered": unanswered,
                "neg_marking": neg_mark,
                "wrong_mcqs": wrong_list,
                "date": datetime.now().strftime("%d %b %Y, %I:%M %p")
            })
            st.session_state.result_saved = True

        st.markdown("### 📊 পরীক্ষার ফলাফল (Result Summary)")
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("🏆 প্রাপ্ত নম্বর", f"{score} / {total_q}")
        r2.metric("📈 শতকরা হার", f"{pct}%")
        r3.metric("✅ সঠিক / ❌ ভুল", f"{correct} টি / {incorrect} টি")
        r4.metric("⏭️ স্কিপ / ⏱️ সময়", f"{unanswered} টি / {t_mins}মি {t_secs}সে")

        a1, a2, a3 = st.columns(3)
        with a1:
            if st.button("🔁 পুনরায় পরীক্ষা দিন (Retake)", use_container_width=True):
                st.session_state.user_answers = {}
                st.session_state.marked_review = set()
                st.session_state.exam_submitted = False
                st.session_state.result_saved = False
                st.session_state.start_time = time.time()
                st.rerun()
        with a2:
            sol_txt = f"LIVE MCQ EXAM REPORT | PDF: {st.session_state.exam_data.get('pdf_name')} | Score: {score}/{total_q}\n" + "="*65 + "\n\n"
            for idx, q in enumerate(mcqs):
                sol_txt += f"Q{idx+1}. {q['question']} [Page: {q['source_page']}]\n"
                for oi, opt in enumerate(q["options"]):
                    sol_txt += f"   ({chr(65+oi)}) {opt}\n"
                sol_txt += f"   -> Correct Answer: {q['options'][q['correct_index']]}\n"
                sol_txt += f"   -> Explanation: {q['explanation']}\n\n"
            st.download_button("📥 সমাধানসহ প্রশ্নপত্র ডাউনলোড", data=sol_txt, file_name="Live_MCQ_Exam_Solution.txt", use_container_width=True)
        with a3:
            if st.button("🏠 নতুন পরীক্ষা তৈরি করুন", use_container_width=True):
                st.session_state.exam_data = None
                st.rerun()

        st.divider()
        st.subheader("📚 বিস্তারিত সমাধান ও ব্যাখ্যা (Detailed Solutions)")
        for idx, q in enumerate(mcqs):
            u_ans = st.session_state.user_answers.get(idx, None)
            c_idx = q["correct_index"]
            st_tag = "⚪ উত্তর দেওয়া হয়নি" if u_ans is None else ("✅ সঠিক" if u_ans == c_idx else "❌ ভুল")
            with st.expander(f"প্রশ্ন {idx+1}: {q['question']} — [{st_tag}]", expanded=True):
                for oi, opt in enumerate(q["options"]):
                    mark = "✅ (সঠিক) " if oi == c_idx else ("❌ (আপনার উত্তর) " if oi == u_ans else "")
                    st.write(f"**{chr(65+oi)}.** {mark}{opt}")
                st.info(f"💡 **ব্যাখ্যা:** {q['explanation']}\n\n📄 **সূত্র (PDF পৃষ্ঠা):** {q['source_page']}")

st.markdown("""
<div class="dark-footer">
    <div>© 2026 Live MCQ Exam Platform. All Rights Reserved.</div>
    <div style="font-style:italic; font-weight:700; color:#7DD3FC;">Dream Big... Prepare Smart...</div>
    <div>Powered by AI • Built for Your Success 🚀</div>
</div>
""", unsafe_allow_html=True)