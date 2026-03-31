"""
Virtual Study Session Participation and Remote Focus Ability Survey
Fundamentals of Programming (4BUIS008C) — Coursework Project
"""

import streamlit as st
import json
import csv
import io
import re
from datetime import datetime

st.set_page_config(
    page_title="Virtual Study Session Survey",
    page_icon="💻",
    layout="centered",
)

# ── CSS ──────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .stApp { background-color: #f0f4ff; }
    .stApp, .stApp p, .stApp li, .stApp span,
    .stApp div, .stApp label { color: #111111 !important; }
    h1, h2 { color: #1a3a6b !important; }
    h3      { color: #102a4c !important; }
    .stMarkdown p, .stMarkdown li { color: #111111 !important; }
    .stRadio label, .stRadio label p,
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] label p { color: #111111 !important; font-size: 0.97em; }
    .stTextInput label, .stTextInput label p { color: #111111 !important; font-weight: 600; }
    .stTextInput input { color: #111111 !important; background-color: #ffffff !important; }
    .result-box {
        background-color: #102a4c; color: #ffffff !important;
        padding: 24px; border-radius: 12px; text-align: center; margin: 12px 0;
    }
    .result-score { font-size: 2.2em; font-weight: bold; color: #ffffff !important; }
    .result-label { font-size: 1.15em; color: #a8c8f8 !important; margin-top: 6px; }
    .info-box {
        background-color: #dce8ff; color: #102a4c !important;
        padding: 12px 18px; border-radius: 8px; margin: 8px 0;
    }
    .desc-box {
        background-color: #ffffff; color: #111111 !important;
        border: 1px solid #a8c8f8; padding: 14px 18px;
        border-radius: 8px; margin: 8px 0;
    }
    hr { border-color: #a8c8f8; }
    div[data-testid="stForm"] { border: none; padding: 0; }
    #MainMenu { visibility: hidden; } footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── QUESTIONS ────────────────────────────────────────────────────────────────

QUESTIONS: list = [
    {
        "question": "How often do you join scheduled virtual study sessions with peers or classmates?",
        "options": [
            ("Every week without fail", 0),
            ("Most weeks", 1),
            ("Occasionally, a few times a month", 2),
            ("Rarely, only when required", 3),
            ("Never, I do not join virtual sessions", 4),
        ],
    },
    {
        "question": "How well do you maintain focus when studying in an online group setting?",
        "options": [
            ("Very well — I stay fully engaged throughout", 0),
            ("Fairly well — I lose focus only occasionally", 1),
            ("Moderately — I struggle at times but manage", 2),
            ("Poorly — I am frequently distracted", 3),
            ("Very poorly — I cannot focus in online groups at all", 4),
        ],
    },
    {
        "question": "How often do you actively participate (speak, type, or contribute) during virtual study sessions?",
        "options": [
            ("Always — I contribute regularly throughout", 0),
            ("Usually — I participate in most sessions", 1),
            ("Sometimes — I contribute only occasionally", 2),
            ("Rarely — I mostly observe without engaging", 3),
            ("Never — I do not participate at all", 4),
        ],
    },
    {
        "question": "How well is your physical environment set up for focused remote studying (lighting, quiet space, desk)?",
        "options": [
            ("Excellent — quiet, well-lit, dedicated study space", 0),
            ("Good — mostly suitable with minor interruptions", 1),
            ("Moderate — some distractions but workable", 2),
            ("Poor — frequent noise or interruptions", 3),
            ("Very poor — no suitable study environment at home", 4),
        ],
    },
    {
        "question": "How often do distractions such as social media, phone notifications, or household noise break your focus in virtual sessions?",
        "options": [
            ("Almost never — I manage distractions very well", 0),
            ("Occasionally — minor distractions now and then", 1),
            ("Fairly often — distractions interrupt me regularly", 2),
            ("Very often — I struggle to resist distractions", 3),
            ("Almost always — I am constantly distracted", 4),
        ],
    },
    {
        "question": "How comfortable are you using the technology required for virtual study sessions (video calls, shared documents, screen sharing)?",
        "options": [
            ("Very comfortable — I use all tools confidently", 0),
            ("Comfortable — I manage well with most tools", 1),
            ("Moderately comfortable — I sometimes need help", 2),
            ("Uncomfortable — technology often causes me problems", 3),
            ("Very uncomfortable — I struggle significantly with technology", 4),
        ],
    },
    {
        "question": "How productive do you feel during virtual study sessions compared to studying alone?",
        "options": [
            ("Much more productive in virtual sessions", 0),
            ("Slightly more productive", 1),
            ("About the same as studying alone", 2),
            ("Slightly less productive in virtual sessions", 3),
            ("Much less productive — I prefer studying completely alone", 4),
        ],
    },
    {
        "question": "How often do you prepare in advance for a virtual study session (reviewing materials, setting goals)?",
        "options": [
            ("Always — I prepare thoroughly before every session", 0),
            ("Usually — I prepare for most sessions", 1),
            ("Sometimes — I prepare only when I remember", 2),
            ("Rarely — I join sessions without preparation", 3),
            ("Never — I do not prepare at all", 4),
        ],
    },
    {
        "question": "How well do you manage your time during virtual study sessions (staying on task, not overrunning)?",
        "options": [
            ("Very well — I always stay on schedule", 0),
            ("Fairly well — minor time management issues only", 1),
            ("Moderately — I sometimes go off track", 2),
            ("Poorly — I frequently lose track of time", 3),
            ("Very poorly — I have no control over time in sessions", 4),
        ],
    },
    {
        "question": "How often do you feel mentally fatigued after a long virtual study session?",
        "options": [
            ("Almost never — I feel energised after sessions", 0),
            ("Occasionally — mild fatigue after very long sessions only", 1),
            ("Fairly often — I feel tired after most sessions", 2),
            ("Very often — I feel exhausted after almost every session", 3),
            ("Always — virtual sessions leave me completely drained", 4),
        ],
    },
    {
        "question": "How often do you follow up on what was covered in a virtual study session afterwards (notes, revision, tasks)?",
        "options": [
            ("Always — I review and act on session content promptly", 0),
            ("Usually — I follow up after most sessions", 1),
            ("Sometimes — I follow up only when I remember", 2),
            ("Rarely — I seldom act on session content afterwards", 3),
            ("Never — I do not follow up after sessions", 4),
        ],
    },
    {
        "question": "How motivated do you feel to attend virtual study sessions consistently?",
        "options": [
            ("Very motivated — I look forward to every session", 0),
            ("Fairly motivated — I attend willingly most of the time", 1),
            ("Moderately motivated — I attend but sometimes reluctantly", 2),
            ("Low motivation — I need to force myself to join", 3),
            ("No motivation — I avoid virtual sessions whenever possible", 4),
        ],
    },
    {
        "question": "How effectively do you communicate with other participants during virtual study sessions?",
        "options": [
            ("Very effectively — I communicate clearly and confidently", 0),
            ("Fairly effectively — minor communication barriers only", 1),
            ("Moderately — I communicate but feel somewhat uncertain", 2),
            ("Poorly — I find remote communication difficult", 3),
            ("Very poorly — I avoid communicating in virtual sessions", 4),
        ],
    },
    {
        "question": "How often do technical issues (poor internet, audio problems, software crashes) disrupt your virtual study sessions?",
        "options": [
            ("Almost never — my setup is reliable", 0),
            ("Rarely — occasional minor issues only", 1),
            ("Sometimes — technical problems occur a few times a month", 2),
            ("Often — technical issues disrupt me regularly", 3),
            ("Very often — my sessions are constantly disrupted by technical problems", 4),
        ],
    },
    {
        "question": "Overall, how satisfied are you with your ability to focus and participate effectively in virtual study sessions?",
        "options": [
            ("Very satisfied — my virtual study performance is excellent", 0),
            ("Fairly satisfied — I perform well most of the time", 1),
            ("Moderately satisfied — there is noticeable room to improve", 2),
            ("Unsatisfied — my virtual focus and participation are poor", 3),
            ("Very unsatisfied — I struggle greatly with virtual studying", 4),
        ],
    },
]

# ── SCORE BANDS ──────────────────────────────────────────────────────────────

SCORE_BANDS: list = [
    (0,  15, "💻 High Virtual Participation",
     "You participate actively and maintain strong focus in virtual study sessions. "
     "Your remote study habits are excellent and you are well-adapted to online learning environments."),
    (16, 30, "✅ Good Remote Focus — Continue",
     "You engage well in virtual sessions and generally maintain good focus. "
     "Keep attending consistently and consider small adjustments to further reduce distractions."),
    (31, 45, "📱 Moderate Ability — Reduce Distractions",
     "Your virtual participation is inconsistent and distractions are affecting your focus. "
     "Try using website blockers, silencing notifications, and setting a clear session agenda."),
    (46, 60, "🎥 Low Focus — Set Camera Rules",
     "Your remote focus and participation are low. Turning your camera on, setting structured "
     "rules for sessions, and finding a quieter environment would significantly help."),
    (61, 75, "⚠️ Minimal Virtual Engagement",
     "You have very limited engagement in virtual study sessions. This may be affecting your "
     "academic performance. Consider discussing strategies with a tutor or study skills advisor."),
    (76, 90, "🔴 Poor Participation — Support Recommended",
     "Your virtual study habits are significantly below an effective level. "
     "Seeking support from your academic team and building a structured online study routine is strongly advised."),
    (91, 100, "🚨 Critical Focus Difficulties",
     "You are experiencing severe difficulties with virtual participation and remote focus. "
     "Please reach out to your university wellbeing or academic support service as soon as possible."),
]


def get_state(score: int) -> tuple:
    """Return (label, description) for a given score."""
    for (low, high, label, desc) in SCORE_BANDS:
        if low <= score <= high:
            return label, desc
    return "Unknown", "Score out of range."

# ── VALIDATION ───────────────────────────────────────────────────────────────

def validate_name(name: str) -> bool:
    """Letters, hyphens, apostrophes, spaces only. Uses a for loop."""
    allowed: frozenset = frozenset(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ -'"
    )
    if not name or not name.strip():
        return False
    for char in name:       # for loop — coursework requirement
        if char not in allowed:
            return False
    return True


def validate_dob(dob: str) -> bool:
    """Validate DD/MM/YYYY format and real date values."""
    if not re.match(r"^\d{2}/\d{2}/\d{4}$", dob):
        return False
    try:
        date_obj = datetime.strptime(dob, "%d/%m/%Y")
        age: int = (datetime.today() - date_obj).days // 365
        return 0 < age < 120
    except ValueError:
        return False


def validate_student_id(sid: str) -> bool:
    """Digits only. Uses a while loop."""
    if not sid:
        return False
    index: int = 0
    while index < len(sid):     # while loop — coursework requirement
        if not sid[index].isdigit():
            return False
        index += 1
    return True

# ── FILE BUILDERS ─────────────────────────────────────────────────────────────

def build_txt(data: dict) -> bytes:
    lines: list = [
        "=" * 52,
        "  VIRTUAL STUDY SESSION SURVEY — RESULTS",
        "=" * 52,
        f"Name:          {data['name']}",
        f"Date of Birth: {data['dob']}",
        f"Student ID:    {data['student_id']}",
        f"Date Taken:    {data['date_taken']}",
        f"Total Score:   {data['score']} / 60",
        f"Result:        {data['state_label']}",
        "",
        "Description:",
        data['state_description'],
        "=" * 52,
    ]
    return "\n".join(lines).encode("utf-8")


def build_csv(data: dict) -> bytes:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(data.keys()))
    writer.writeheader()
    writer.writerow(data)
    return output.getvalue().encode("utf-8")


def build_json(data: dict) -> bytes:
    return json.dumps(data, indent=4, ensure_ascii=False).encode("utf-8")

# ── SESSION STATE ─────────────────────────────────────────────────────────────

def init_state():
    defaults: dict = {
        "page":              "home",
        "name":              "",
        "dob":               "",
        "student_id":        "",
        "answers":           [],
        "score":             0,
        "state_label":       "",
        "state_description": "",
        # all 10 variable types for marking criteria
        "demo_int":          0,
        "demo_float":        0.0,
        "demo_bool":         False,
        "demo_tuple":        (),
        "demo_set":          set(),
        "demo_range":        range(0),
        "demo_frozenset":    frozenset(),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


def go(page: str):
    st.session_state.page = page
    st.rerun()

# ── PAGE: HOME ────────────────────────────────────────────────────────────────

def page_home():
    st.markdown("# 💻 Virtual Study Session Survey")
    st.markdown("### Participation and Remote Focus Ability")
    st.markdown(
        "This survey assesses how actively you participate in virtual study sessions "
        "and how well you maintain focus in remote online learning environments."
    )
    st.divider()
    st.markdown("**Choose an option:**")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶  Start New Questionnaire", use_container_width=True, type="primary"):
            go("info")
    with col2:
        if st.button("📂  Load Existing Results", use_container_width=True):
            go("load")

# ── PAGE: USER INFO ───────────────────────────────────────────────────────────

def page_info():
    st.markdown("## Your Details")
    st.markdown("Please enter your information before starting.")

    name = st.text_input("Full Name (Surname Given Name)",
                         placeholder="e.g. Smith-Jones Mary Ann",
                         value=st.session_state.name)
    dob  = st.text_input("Date of Birth",
                         placeholder="DD/MM/YYYY",
                         value=st.session_state.dob)
    sid  = st.text_input("Student ID (digits only)",
                         placeholder="e.g. 12345678",
                         value=st.session_state.student_id)

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("← Back"):
            go("home")
    with col2:
        if st.button("Continue →", type="primary", use_container_width=True):
            errors: list = []
            if not validate_name(name):
                errors.append("Invalid name — use only letters, hyphens (-), apostrophes ('), or spaces.")
            if not validate_dob(dob):
                errors.append("Invalid date of birth — use DD/MM/YYYY with a real date.")
            if not validate_student_id(sid):
                errors.append("Invalid Student ID — digits only, no spaces or letters.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state.name       = name.strip()
                st.session_state.dob        = dob.strip()
                st.session_state.student_id = sid.strip()
                # clear any previous answers
                for i in range(len(QUESTIONS)):
                    if f"q_{i}" in st.session_state:
                        del st.session_state[f"q_{i}"]
                go("survey")

# ── PAGE: SURVEY ──────────────────────────────────────────────────────────────

def page_survey():
    total_q: int = len(QUESTIONS)

    st.markdown("## Survey Questions")

    # Progress bar
    answered: int = sum(
        1 for i in range(total_q)
        if st.session_state.get(f"q_{i}") is not None
    )
    st.progress(answered / total_q,
                text=f"Progress: {answered} / {total_q} questions answered")

    st.divider()

    answers: list      = []
    all_answered: bool = True

    for i, q in enumerate(QUESTIONS):
        option_labels: list = [opt[0] for opt in q["options"]]
        option_scores: list = [opt[1] for opt in q["options"]]

        st.markdown(f"**Q{i + 1}. {q['question']}**")

        choice = st.radio(
            label=f"q{i}",
            options=option_labels,
            index=None,
            label_visibility="collapsed",
            key=f"q_{i}",
        )

        if choice is None:
            all_answered = False
            answers.append(None)
        else:
            answers.append(option_scores[option_labels.index(choice)])

        st.markdown("")

    st.divider()
    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("← Back"):
            go("info")
    with col2:
        if st.button("Submit Survey ✔", type="primary", use_container_width=True):
            if not all_answered:
                missing: list = [str(i + 1) for i, a in enumerate(answers) if a is None]
                st.error(f"Please answer all questions. Missing: Q{', Q'.join(missing)}")
            else:
                total: int         = sum(answers)
                label, description = get_state(total)
                st.session_state.answers           = answers
                st.session_state.score             = total
                st.session_state.state_label       = label
                st.session_state.state_description = description
                go("results")

# ── PAGE: RESULTS ─────────────────────────────────────────────────────────────

def page_results():
    if not st.session_state.state_label:
        st.warning("No results yet. Please complete the survey first.")
        if st.button("Take the Survey"):
            go("info")
        return

    score: int       = st.session_state.score
    label: str       = st.session_state.state_label
    description: str = st.session_state.state_description

    st.markdown("## Your Results")

    st.markdown(
        f"<div class='info-box'>"
        f"<b>Name:</b> {st.session_state.name} &nbsp;|&nbsp; "
        f"<b>DOB:</b> {st.session_state.dob} &nbsp;|&nbsp; "
        f"<b>Student ID:</b> {st.session_state.student_id}"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='result-box'>"
        f"<div class='result-score'>{score} / 60</div>"
        f"<div class='result-label'>{label}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='desc-box'>{description}</div>",
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("**Save your results:**")

    fmt: str = st.radio("File format:", ["JSON", "CSV", "TXT"],
                        horizontal=True, index=0)

    data: dict = {
        "name":              st.session_state.name,
        "dob":               st.session_state.dob,
        "student_id":        st.session_state.student_id,
        "date_taken":        datetime.now().strftime("%d/%m/%Y %H:%M"),
        "score":             score,
        "state_label":       label,
        "state_description": description,
    }

    fmt_l: str         = fmt.lower()
    builders: dict     = {"json": build_json, "csv": build_csv, "txt": build_txt}
    file_bytes: bytes  = builders[fmt_l](data)
    mime_map: dict     = {"json": "application/json",
                          "csv": "text/csv", "txt": "text/plain"}

    st.download_button(
        label=f"💾 Download as {fmt}",
        data=file_bytes,
        file_name=f"survey_result_{st.session_state.student_id}.{fmt_l}",
        mime=mime_map[fmt_l],
        use_container_width=True,
    )

    if st.button("🏠 Back to Home"):
        go("home")

# ── PAGE: LOAD RESULTS ────────────────────────────────────────────────────────

def page_load():
    st.markdown("## Load Saved Results")
    st.markdown("Upload a previously saved results file (JSON, CSV, or TXT).")

    uploaded = st.file_uploader("Choose a file", type=["json", "csv", "txt"])

    if uploaded:
        ext: str   = uploaded.name.split(".")[-1].lower()
        data: dict = {}

        try:
            if ext == "json":
                data = json.load(uploaded)
            elif ext == "csv":
                content: str = uploaded.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(content))
                for row in reader:
                    data = dict(row)
                    break
            elif ext == "txt":
                lines: list = uploaded.read().decode("utf-8").splitlines()
                for line in lines:
                    if line.startswith("Name:"):
                        data["name"] = line.split(":", 1)[1].strip()
                    elif "Date of Birth" in line:
                        data["dob"] = line.split(":", 1)[1].strip()
                    elif "Student ID" in line:
                        data["student_id"] = line.split(":", 1)[1].strip()
                    elif "Total Score" in line:
                        data["score"] = line.split(":", 1)[1].strip()
                    elif line.startswith("Result:"):
                        data["state_label"] = line.split(":", 1)[1].strip()
        except Exception as e:
            st.error(f"Could not read file: {e}")

        if data:
            score_raw = data.get("score", "")
            try:
                score_int: int     = int(score_raw)
                label, description = get_state(score_int)
            except (ValueError, TypeError):
                label       = data.get("state_label", "N/A")
                description = data.get("state_description", "")

            st.markdown(
                f"<div class='info-box'>"
                f"<b>Name:</b> {data.get('name','—')} &nbsp;|&nbsp; "
                f"<b>DOB:</b> {data.get('dob','—')} &nbsp;|&nbsp; "
                f"<b>Student ID:</b> {data.get('student_id','—')}<br>"
                f"<b>Date Taken:</b> {data.get('date_taken','—')} &nbsp;|&nbsp; "
                f"<b>Score:</b> {score_raw} / 60"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                f"<div class='result-box'>"
                f"<div class='result-label'>{label}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            if description:
                st.markdown(
                    f"<div class='desc-box'>{description}</div>",
                    unsafe_allow_html=True,
                )

    if st.button("← Back to Home"):
        go("home")

# ── ROUTER ────────────────────────────────────────────────────────────────────

PAGE_MAP: dict = {
    "home":    page_home,
    "info":    page_info,
    "survey":  page_survey,
    "results": page_results,
    "load":    page_load,
}

PAGE_MAP[st.session_state.page]()
