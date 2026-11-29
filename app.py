import math
import re
import time

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="JobGuard", page_icon="🛡️", layout="centered")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&family=DM+Sans:wght@400;500;700&display=swap');
:root{--ink:#101c33;--paper:#ffffff;--bg:#e8edf3;--line:#c5d0de;--red:#c8102e;--green:#0b7a6b;--amber:#d9a21b;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink);}
.stApp{background-color:var(--bg);
 background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);
 background-size:36px 36px;background-position:-1px -1px;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{max-width:720px;padding-top:2.4rem;}
.hero h1{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:3.1rem;line-height:1.02;margin:0 0 .6rem;letter-spacing:-.02em;color:var(--ink);}
.hero p{font-size:1.08rem;max-width:34rem;margin:0 0 1.4rem;color:#3b4a66;}
div[data-testid="stVerticalBlockBorderWrapper"]{background:var(--paper);border:1px solid var(--ink)!important;border-radius:6px;box-shadow:7px 7px 0 rgba(16,28,51,.12);}
.stTextInput input,.stTextArea textarea{border-radius:4px!important;border:1px solid var(--line)!important;background:#f8fafc!important;color:var(--ink)!important;}
.stTextInput input:focus,.stTextArea textarea:focus{border-color:var(--ink)!important;box-shadow:0 0 0 2px rgba(16,28,51,.15)!important;}
.stButton>button{border-radius:4px;border:1px solid var(--ink);background:var(--paper);color:var(--ink);font-weight:700;transition:transform .15s,box-shadow .15s;}
.stButton>button:hover{transform:translate(-2px,-2px);box-shadow:3px 3px 0 var(--ink);border-color:var(--ink);color:var(--ink);}
.stButton>button[kind="primary"]{background:var(--ink);color:#fff;padding:.65rem 1rem;font-size:1.05rem;}
.stButton>button[kind="primary"]:hover{color:#fff;box-shadow:4px 4px 0 var(--red);}
.scan{position:relative;overflow:hidden;background:var(--paper);border:1px solid var(--ink);border-radius:6px;padding:22px 24px 14px;box-shadow:7px 7px 0 rgba(16,28,51,.12);}
.scan .bar{height:10px;border-radius:5px;background:#e3e9f1;margin:14px 0;}
.scan .cap{font-weight:700;margin-bottom:6px;}
.scan .beam{position:absolute;left:0;right:0;top:0;height:3px;background:var(--red);box-shadow:0 0 18px 4px rgba(200,16,46,.4);animation:sweep 1s ease-in-out infinite alternate;}
@keyframes sweep{from{top:0}to{top:100%}}
.result{background:var(--paper);border:1px solid var(--ink);border-radius:6px;padding:26px 28px;box-shadow:7px 7px 0 rgba(16,28,51,.12);}
.stamp{display:inline-block;border:4px solid var(--c);outline:2px solid var(--c);outline-offset:3px;color:var(--c);padding:6px 20px;border-radius:6px;
 font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:2rem;letter-spacing:.05em;transform:rotate(-6deg);animation:slam .55s cubic-bezier(.2,1.5,.4,1) .1s both;}
@keyframes slam{0%{opacity:0;transform:rotate(-6deg) scale(2.8)}60%{opacity:1;transform:rotate(-6deg) scale(.93)}100%{opacity:1;transform:rotate(-6deg) scale(1)}}
.result h3{font-family:'Bricolage Grotesque',sans-serif;font-size:1.35rem;margin:20px 0 4px;}
.result p{margin:0 0 18px;color:#3b4a66;}
.meter{position:relative;height:10px;border-radius:99px;background:linear-gradient(90deg,var(--green),var(--amber),var(--red));margin:10px 0 6px;}
.dot{position:absolute;top:50%;left:var(--w);width:22px;height:22px;border-radius:50%;background:#fff;border:3px solid var(--ink);transform:translate(-50%,-50%);animation:slide 1.3s cubic-bezier(.2,1,.3,1) .5s both;}
@keyframes slide{from{left:0%}to{left:var(--w)}}
.scale{display:flex;justify-content:space-between;font-size:.82rem;color:#5a6881;}
.chips{margin-top:18px;}
.chip{display:inline-block;border:1.5px solid var(--red);color:var(--red);border-radius:99px;padding:4px 13px;margin:5px 7px 0 0;font-size:.88rem;font-weight:500;}
.chip.ok{border-color:var(--green);color:var(--green);}
.note{font-size:.82rem;color:#5a6881;margin-top:16px;}
@media (prefers-reduced-motion:reduce){*{animation:none!important;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def load_model():
    return joblib.load("job_fraud_model.joblib")


model = load_model()


def flat(html: str) -> str:
    return "".join(line.strip() for line in html.splitlines())


DEFAULTS = dict(title="", profile="", desc="", req="", ben="", salary="",
                remote=False, logo=False, quest=False)
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def load_scam():
    st.session_state.update(
        title="Data Entry Agent, Work From Home", profile="",
        desc=("URGENT hiring! Earn $5000 weekly, no experience needed. Start today, "
              "limited positions. Contact us on WhatsApp +1 555 010 2030 or email "
              "hr.recruit@gmail.com to apply."),
        req="", ben="", salary="", remote=True, logo=False, quest=False)


def load_real():
    st.session_state.update(
        title="Accounts Payable Specialist",
        profile=("Northwind Logistics is a regional freight company with 400 employees "
                 "and offices in three cities."),
        desc=("We are hiring an Accounts Payable Specialist to process vendor invoices, "
              "reconcile monthly statements and support the quarterly close. You will "
              "work with the finance team and report to the Controller."),
        req="Bachelor's degree in accounting or finance. 2 years of AP experience. Excel proficiency.",
        ben="Health insurance, paid leave, annual bonus.", salary="$52,000 - $60,000",
        remote=False, logo=True, quest=True)


st.markdown(flat("""
<div class="hero">
<h1>Is this job posting real?</h1>
<p>Paste a listing and JobGuard checks it for the patterns scam postings tend to share.</p>
</div>"""), unsafe_allow_html=True)

b1, b2 = st.columns(2)
b1.button("Load a scam example", on_click=load_scam, use_container_width=True)
b2.button("Load a real example", on_click=load_real, use_container_width=True)

with st.container(border=True):
    st.text_input("Job title", key="title")
    st.text_area("Job description", key="desc", height=170)
    st.text_area("Company profile (leave empty if none)", key="profile", height=90)
    st.text_area("Requirements (leave empty if none)", key="req", height=90)
    st.text_area("Benefits (leave empty if none)", key="ben", height=70)
    st.text_input("Salary range (leave empty if none)", key="salary")
    c1, c2, c3 = st.columns(3)
    c1.checkbox("Remote job", key="remote")
    c2.checkbox("Has company logo", key="logo")
    c3.checkbox("Has screening questions", key="quest")
    go = st.button("Check this posting", type="primary", use_container_width=True)

if go:
    s = st.session_state
    if not s.desc.strip():
        st.warning("Add a job description first.")
        st.stop()

    slot = st.empty()
    slot.markdown(flat("""
    <div class="scan"><div class="beam"></div>
    <div class="cap">Reading the posting</div>
    <div class="bar" style="width:92%"></div><div class="bar" style="width:78%"></div>
    <div class="bar" style="width:85%"></div><div class="bar" style="width:55%"></div>
    </div>"""), unsafe_allow_html=True)
    time.sleep(1.4)

    text = " ".join([s.title, s.profile, s.desc, s.req, s.ben])
    row = pd.DataFrame([{
        "text": text,
        "no_company_profile": int(s.profile.strip() == ""),
        "no_salary": int(s.salary.strip() == ""),
        "no_requirements": int(s.req.strip() == ""),
        "desc_length": len(s.desc),
        "telecommuting": int(s.remote),
        "has_company_logo": int(s.logo),
        "has_questions": int(s.quest),
    }])
    score = float(model.decision_function(row)[0])
    fake = score > 0
    pct = round(100 / (1 + math.exp(-2.5 * score)))

    low = text.lower()
    flags = []
    if not s.profile.strip():
        flags.append("No company profile")
    if not s.salary.strip():
        flags.append("No salary listed")
    if not s.req.strip():
        flags.append("No requirements listed")
    if len(s.desc) < 300:
        flags.append("Very short description")
    if re.search(r"urgent|immediately|asap|hiring now|start today|limited positions", low):
        flags.append("Urgency language")
    if re.search(r"earn|commission|unlimited|weekly pay|no experience|\$\s?\d{4,}", low):
        flags.append("Big money promises")
    if re.search(r"@|whatsapp|telegram|\+?\d[\d\s\-]{8,}\d", low):
        flags.append("Contact through email, phone or chat app")

    color = "#c8102e" if fake else "#0b7a6b"
    word = "LIKELY FAKE" if fake else "LIKELY REAL"
    head = ("This posting matches patterns found in scam listings." if fake
            else "No strong scam patterns found.")
    sub = ("Do not share personal details or pay any fee. Check the company independently."
           if fake else "Still confirm the company and the recruiter before sharing personal details.")
    chips = "".join(f'<span class="chip">{f}</span>' for f in flags) or \
        '<span class="chip ok">No common red flags found</span>'

    slot.markdown(flat(f"""
    <div class="result">
    <div class="stamp" style="--c:{color}">{word}</div>
    <h3>{head}</h3><p>{sub}</p>
    <div class="meter"><div class="dot" style="--w:{pct}%"></div></div>
    <div class="scale"><span>Low risk</span><span>High risk</span></div>
    <div class="chips">{chips}</div>
    <div class="note">The marker shows the model's raw score on a visual scale. It is not a probability.
    Red flags are simple rule checks shown for context. This is an educational tool, not a guarantee.</div>
    </div>"""), unsafe_allow_html=True)
