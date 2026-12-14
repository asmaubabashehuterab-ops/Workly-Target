import sqlite3
from pathlib import Path
from datetime import datetime
import streamlit as st

# ===================== CONFIG =====================
st.set_page_config(
    page_title="WORKLY | Your Talent. Your World.",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = Path(__file__).with_name("workly_global.db")

# ===================== THEME =====================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F4F7F8; color: #1E293B; }
[data-testid="stSidebar"] { background: #182A43; }
[data-testid="stSidebar"] * { color: #F4F8FB !important; }
.hero {
    background: linear-gradient(120deg, #182A43 0%, #25415B 72%, #2B8C83 100%);
    padding: 2rem 2.2rem; border-radius: 22px; color: white;
    margin: .2rem 0 1.4rem 0;
}
.hero h1 { color: white; font-size: 2.15rem; margin: 0 0 .35rem 0; font-family: Manrope, sans-serif; }
.hero p { color: #D4E2EC; margin: 0; font-size: 1rem; }
.eyebrow { color: #86D4C5; text-transform: uppercase; letter-spacing: .14em; font-size: .75rem; font-weight: 800; }
.listing {
    background: white; border: 1px solid #E4EAF0; border-radius: 18px;
    padding: 1.2rem 1.4rem; margin: .5rem 0 1rem 0;
}
.listing h3 { margin: 0 0 .3rem 0; color: #1E293B; font-size: 1.15rem; }
.meta { color: #2B8C83; font-size: .84rem; font-weight: 700; margin-bottom: .65rem; }
.smallmuted { color: #738094; font-size: .88rem; }
.metric-card {
    background: white; border: 1px solid #E4EAF0; border-radius: 16px;
    padding: 1.1rem 1rem; text-align: center;
}
.metric-card h2 { color: #2B8C83; font-size: 2rem; margin: 0; }
.metric-card p { color: #738094; margin: .2rem 0 0 0; font-size: .82rem; }
.stButton>button { border-radius: 10px; font-weight: 700; }
div[data-testid="stChatMessage"] { border-radius: 14px; }
</style>
""", unsafe_allow_html=True)

# ===================== DATABASE =====================
def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db_connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS opportunities(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, category TEXT, kind TEXT, location TEXT, mode TEXT,
            description TEXT, skills TEXT, status TEXT DEFAULT 'Open', created TEXT
        );
        CREATE TABLE IF NOT EXISTS applications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opportunity_id INTEGER, applicant TEXT, note TEXT, status TEXT DEFAULT 'Submitted', created TEXT
        );
        CREATE TABLE IF NOT EXISTS saved(
            opportunity_id INTEGER PRIMARY KEY
        );
        CREATE TABLE IF NOT EXISTS profiles(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, profession TEXT, location TEXT, skills TEXT, bio TEXT, portfolio TEXT
        );
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT, body TEXT, created TEXT
        );
        """)
        if conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == 0:
            samples = [
                ("Interior Design Concept — Bedroom", "Interior Design", "Practice Project", "Worldwide", "Remote",
                 "Create a calm bedroom concept for a client. Present a layout idea, a materials palette and three design decisions.",
                 "Space planning, moodboards, colour theory", "Open"),
                ("Junior UI Designer", "Design", "Opportunity", "Worldwide", "Remote",
                 "Create clean and accessible interface designs.", "Figma, layout, typography", "Open"),
                ("Social Media Content Assistant", "Marketing", "Freelance", "Accra, Ghana", "Remote",
                 "Help a small brand plan a week of social posts and captions.", "Writing, social media, creativity", "Open"),
                ("Brand Starter Package", "Graphic Design", "Service", "Worldwide", "Remote",
                 "Create a simple brand direction for a small business.", "Branding, illustration, communication", "Open"),
                ("Website Refresh for a Café", "Web Design", "Project", "Worldwide", "Remote",
                 "Suggest a refreshed homepage structure and improvements to the customer experience.", "Web design, UX, HTML/CSS", "Open"),
                ("Study Notes & Tutoring", "Education", "Service", "Abuja, Nigeria", "Hybrid",
                 "Offer beginner-friendly tutoring or help students organise study materials.", "Communication, subject knowledge", "Open"),
                ("Product Photo Planning", "Photography", "Project", "Nairobi, Kenya", "Hybrid",
                 "Plan a product-photo set for a small handmade business.", "Photography, composition, editing", "Open"),
            ]
            for sample in samples:
                conn.execute("""INSERT INTO opportunities
                    (title,category,kind,location,mode,description,skills,status,created)
                    VALUES(?,?,?,?,?,?,?,?,?)""", (*sample, datetime.now().isoformat(timespec="minutes")))

init_db()

# ===================== HELPERS =====================
def fetch_opportunities(search_text="", category="All", kind="All"):
    sql = "SELECT * FROM opportunities WHERE status='Open'"
    args = []
    if search_text:
        sql += " AND (title LIKE ? OR category LIKE ? OR location LIKE ? OR description LIKE ? OR skills LIKE ?)"
        args += [f"%{search_text}%"] * 5
    if category != "All":
        sql += " AND category=?"
        args.append(category)
    if kind != "All":
        sql += " AND kind=?"
        args.append(kind)
    sql += " ORDER BY id DESC"
    with db_connect() as conn:
        return conn.execute(sql, args).fetchall()

def save_opportunity(oid):
    with db_connect() as conn:
        conn.execute("INSERT OR IGNORE INTO saved(opportunity_id) VALUES(?)", (oid,))

def card_header(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)

def assistant_reply(question):
    q = question.lower()
    if any(x in q for x in ["cv", "resume"]):
        return "CV tip: use a clear professional summary, highlight relevant skills and projects, and tailor your CV to each opportunity. If you are new, include practice projects and label them honestly."
    if any(x in q for x in ["client", "service", "freelance", "offer"]):
        return "Service tip: explain who you help, what you deliver, what information you need, and the boundaries of your service. Agree on scope before beginning real work."
    if any(x in q for x in ["portfolio", "experience", "example"]):
        return "Portfolio tip: you can start with self-directed practice projects. Explain the goal, your process and your decisions. Clearly label sample work as practice."
    if any(x in q for x in ["apply", "application", "proposal"]):
        return "Application tip: respond to the actual brief, introduce yourself briefly, explain why your skills fit, and include one relevant example. Avoid sending the same generic message to every listing."
    if any(x in q for x in ["job", "career", "profession", "work"]):
        return "Career tip: explore the daily tasks of a role, identify the skills it needs, and try a small practice assignment before deciding whether it suits you."
    if any(x in q for x in ["remote", "worldwide", "country", "location"]):
        return "Location tip: check each listing's location and Remote/Hybrid/On-site label. Workly's current listings are sample data, not verified live vacancies."
    return "Try defining your goal, the skill you need, and one small step to practise. Workly Help can guide you with CVs, portfolios, client messages, career exploration and application preparation. This demo helper is rule-based, not live AI."

# ===================== SIDEBAR =====================
with st.sidebar:
    st.markdown("## 🌍 WORKLY")
    st.caption("YOUR TALENT. YOUR WORLD.")
    page = st.radio(
        "Workspace",
        ["Discover", "Career Lab", "Offer Services", "My Profile", "Applications", "Dashboard", "Workly Help"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**A place to explore skills,**")
    st.markdown("**find projects and grow.**")
    st.caption("Prototype · Sample listings · Payments are not live yet")

# ===================== DISCOVER =====================
if page == "Discover":
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">Opportunity is everywhere</div>
      <h1>Your next opportunity could be anywhere.</h1>
      <p>Explore jobs, services, projects and people looking for talent.</p>
    </div>
    """, unsafe_allow_html=True)
    col1, col2, col3 = st.columns([4, 1.4, 1.2])
    with col1:
        search = st.text_input("Search", placeholder="Job title, skill, project or location", label_visibility="collapsed")
    with col2:
        category = st.selectbox("Category", ["All", "Interior Design", "Design", "Marketing", "Graphic Design", "Education", "Web Design", "Photography"])
    with col3:
        kind = st.selectbox("Type", ["All", "Opportunity", "Freelance", "Project", "Service", "Practice Project"])
    listings = fetch_opportunities(search, category, kind)
    st.caption(f"{len(listings)} sample listing(s)")
    if not listings:
        st.info("No matches yet. Try a different search.")
    for item in listings:
        st.markdown(f"""
        <div class="listing">
          <h3>{item['title']}</h3>
          <div class="meta">{item['kind']} · {item['category']} · {item['location']} · {item['mode']}</div>
          <p>{item['description']}</p>
          <div class="smallmuted"><b>Skills:</b> {item['skills']}</div>
        </div>
        """, unsafe_allow_html=True)
        a, b, _ = st.columns([1.2, 1.5, 6])
        with a:
            if st.button("☆ Save", key=f"save_{item['id']}"):
                save_opportunity(item["id"])
                st.success("Saved to your dashboard.")
        with b:
            if st.button("Respond / Apply", key=f"apply_{item['id']}"):
                st.session_state["selected_opportunity"] = item["id"]
                st.session_state["apply_title"] = item["title"]
                st.session_state["apply_form_open"] = True
    if st.session_state.get("apply_form_open", False):
        st.divider()
        st.subheader(f"Respond to: {st.session_state.get('apply_title', '')}")
        with st.form("application_form"):
            applicant = st.text_input("Your name")
            note = st.text_area("Short introduction or proposal")
            submit = st.form_submit_button("Submit response")
        if submit:
            if not applicant.strip() or not note.strip():
                st.warning("Please add your name and message.")
            else:
                with db_connect() as conn:
                    conn.execute("""INSERT INTO applications(opportunity_id,applicant,note,created)
                        VALUES(?,?,?,?)""",
                        (st.session_state["selected_opportunity"], applicant.strip(), note.strip(),
                         datetime.now().isoformat(timespec="minutes")))
                st.success("Response saved in this prototype.")
                st.session_state["apply_form_open"] = False
                st.rerun()

# ===================== CAREER LAB =====================
elif page == "Career Lab":
    card_header("Career Lab", "Try fictional mini-assignments and explore what a profession does.")
    briefs = {
        "Interior Designer": ("A client wants a calm bedroom with storage and a study corner.",
                            "Write a concept, list three design choices and explain how you would use the space."),
        "Graphic Designer": ("A new bakery needs a simple identity for opening day.",
                           "Suggest a brand mood, three colours, a logo idea and one social post."),
        "Web Designer": ("A neighbourhood café wants its website to be easier to use on phones.",
                        "Outline homepage sections and suggest two usability improvements."),
        "Social Media Manager": ("A handmade accessories shop wants a week of posts.",
                               "Plan three post ideas and write one caption."),
        "Architect": ("A family needs a compact home concept with daylight and practical circulation.",
                     "Describe the zones, how people move and one sustainability idea."),
        "Tutor": ("A learner is overwhelmed by a school topic.",
                  "Write a simple three-step explanation plan."),
        "Photographer": ("A small shop needs product images for its online catalogue.",
                     "Plan the background, lighting approach and three angles."),
    }
    role = st.selectbox("Choose a profession", list(briefs.keys()))
    st.markdown('<div class="listing">', unsafe_allow_html=True)
    st.markdown("**PRACTICE BRIEF**")
    st.write(briefs[role][0])
    st.markdown("**YOUR TASK**")
    st.write(briefs[role][1])
    st.markdown("</div>", unsafe_allow_html=True)
    work = st.text_area("Your practice response / ideas", height=220, placeholder="Write your ideas here...")
    if st.button("Review my approach"):
        if not work.strip():
            st.warning("Write a few ideas first.")
        else:
            st.success("Practice response captured for this session. Check whether you addressed the brief, explained your choices and made the next step clear.")
    st.caption("Practice briefs are fictional. They are not paid jobs or real client commitments.")

# ===================== OFFER SERVICES =====================
elif page == "Offer Services":
    card_header("Offer Your Services", "Share what you can do and help people discover your skills.")
    with st.form("service_form"):
        service_title = st.text_input("Service title", "Interior design consultation")
        service_category = st.text_input("Category", "Interior Design")
        service_location = st.text_input("Location", "Worldwide")
        delivery = st.selectbox("Delivery style", ["Remote", "Hybrid", "On-site"])
        service_description = st.text_area("What do you offer? Who does it help?", height=130)
        service_skills = st.text_input("Skills / requirements", "Space planning, moodboards, colour direction")
        publish = st.form_submit_button("Publish service")
    if publish:
        if not service_title.strip() or not service_category.strip() or not service_description.strip():
            st.warning("Fill in the title, category and description.")
        else:
            with db_connect() as conn:
                conn.execute("""INSERT INTO opportunities(title,category,kind,location,mode,description,skills,status,created)
                VALUES(?,?,?,?,?,?,?,'Open',?)""",
                (service_title.strip(), service_category.strip(), "Service", service_location.strip() or "Worldwide",
                 delivery, service_description.strip(), service_skills.strip(), datetime.now().isoformat(timespec="minutes")))
            st.success("Service added to the prototype marketplace!")
    st.markdown("#### Tips for a clear service listing")
    st.write("- Say exactly what you deliver.")
    st.write("- Mention your skills and tools honestly.")
    st.write("- Show examples of your work, if you have them.")
    st.write("- Agree on scope before beginning real work.")

# ===================== PROFILE =====================
elif page == "My Profile":
    card_header("My Professional Profile", "Create a simple introduction for your Workly workspace.")
    with st.form("profile_form"):
        profile_name = st.text_input("Name")
        profession = st.text_input("Profession / role")
        location = st.text_input("Location")
        skills = st.text_input("Skills (comma-separated)")
        bio = st.text_area("About you", height=140)
        portfolio = st.text_input("Portfolio link or description")
        save_profile_btn = st.form_submit_button("Save profile")
    if save_profile_btn:
        if not profile_name.strip():
            st.warning("Please enter a name.")
        else:
            with db_connect() as conn:
                conn.execute("""INSERT INTO profiles(name,profession,location,skills,bio,portfolio)
                    VALUES(?,?,?,?,?,?)""",
                    (profile_name.strip(), profession.strip(), location.strip(), skills.strip(),
                     bio.strip(), portfolio.strip()))
            st.success("Profile saved locally.")

# ===================== APPLICATIONS =====================
elif page == "Applications":
    card_header("My Applications", "Your submitted responses and proposals.")
    with db_connect() as conn:
        apps = conn.execute("""SELECT applications.*, opportunities.title
        FROM applications LEFT JOIN opportunities
        ON applications.opportunity_id=opportunities.id
        ORDER BY applications.id DESC""").fetchall()
    if not apps:
        st.info("No applications yet. Browse Discover and respond to an opportunity.")
    else:
        for app in apps:
            with st.container(border=True):
                st.markdown(f"**{app['title'] or 'Opportunity'}**")
                st.caption(f"{app['applicant']} · Submitted {app['created']}")
                st.write(app["note"])

# ===================== DASHBOARD =====================
elif page == "Dashboard":
    card_header("Your Dashboard", "A snapshot of your Workly activity.")
    with db_connect() as conn:
        open_count = conn.execute("SELECT COUNT(*) FROM opportunities WHERE status='Open'").fetchone()[0]
        app_count = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        saved_count = conn.execute("SELECT COUNT(*) FROM saved").fetchone()[0]
        profile_count = conn.execute("SELECT COUNT(*) FROM profiles").fetchone()[0]
    metrics = st.columns(4)
    for col, label, val in zip(metrics, ["Open listings", "Responses sent", "Saved listings", "Profiles saved"],
                               [open_count, app_count, saved_count, profile_count]):
        with col:
            st.markdown(f'<div class="metric-card"><h2>{val}</h2><p>{label}</p></div>', unsafe_allow_html=True)
    st.markdown("### Workly earnings model")
    st.info(
        "Workly is planned to earn a commission when a customer successfully pays "
        "for a service. This prototype does not collect payments or transfer money."
    )
    commission_rate = st.number_input(
        "Illustrative Workly commission (%)", min_value=0.0, max_value=30.0,
        value=8.0, step=0.5
    )
    service_amount = st.number_input(
        "Example service price", min_value=0.0, value=100.0, step=10.0
    )
    st.metric("Example Workly commission", f"{service_amount * commission_rate / 100:.2f}")
    st.caption("Example only. No real transaction is being made.")
    st.markdown("### Your next steps")
    st.markdown("""
    - Complete your profile.
    - Save opportunities that match your skills.
    - Try a Career Lab assignment.
    - Create a clear service listing.
    - Prepare a thoughtful introduction before responding.
    """)

# ===================== HELP CHAT =====================
elif page == "Workly Help":
    card_header("Workly Help", "A built-in demo guide for career, service and marketplace questions.")
    st.info("This is an offline demo helper with preset logic. It is not connected to ChatGPT or live internet.")
    if "help_history" not in st.session_state:
        st.session_state.help_history = [
            {"role": "assistant", "content": "Welcome! Ask me about careers, CVs, portfolios, services, applications or using Workly."}
        ]
    for message in st.session_state.help_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    prompt = st.chat_input("Ask Workly Help...")
    if prompt:
        st.session_state.help_history.append({"role": "user", "content": prompt})
        response = assistant_reply(prompt)
        st.session_state.help_history.append({"role": "assistant", "content": response})
        st.rerun()
