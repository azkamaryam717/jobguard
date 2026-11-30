import math
import re
import time

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="JobGuard", page_icon="🛡️", layout="centered")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;500;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:#05040b radial-gradient(ellipse at 50% 20%,rgba(124,58,237,.25),transparent 55%);}
#MainMenu,footer,header{visibility:hidden;}
.block-container{max-width:900px;padding-top:1.4rem;}
label p,[data-testid="stWidgetLabel"] p,.stCheckbox p,.stMarkdown p{color:#d9d6f0!important;}
.nav{display:flex;justify-content:space-between;align-items:center;padding:2px 0 8px;}
.nav b{font:700 1.3rem 'Space Grotesk',sans-serif;color:#fff;}
.nav span{color:#a9a5c4;font-size:.9rem;}
.stage{position:relative;height:470px;perspective:1000px;overflow:hidden;}
.headline{position:absolute;left:0;top:44px;max-width:340px;z-index:4;margin:0;font:700 2.6rem/1.05 'Space Grotesk',sans-serif;letter-spacing:-.02em;color:#fff;text-shadow:0 2px 24px #000;}
.blurb{position:absolute;right:0;bottom:14px;max-width:250px;z-index:4;margin:0;font-size:.9rem;line-height:1.45;color:#b9b5d6;}
.orb{position:absolute;left:50%;top:50%;width:250px;height:250px;margin:-125px 0 0 -125px;border-radius:50%;
 background:radial-gradient(circle at 35% 30%,var(--c1),var(--c2) 48%,var(--c3) 100%);
 box-shadow:0 0 100px 24px var(--glow),inset -20px -24px 60px rgba(0,0,0,.45);
 animation:morph 9s ease-in-out infinite;transition:background 1s;}
.orb::after{content:"";position:absolute;inset:0;border-radius:inherit;mix-blend-mode:overlay;
 background:conic-gradient(from 0deg,rgba(255,255,255,.6),transparent 20%,rgba(255,255,255,.35) 42%,transparent 62%,rgba(255,255,255,.5) 82%,transparent);
 animation:spin 14s linear infinite;}
@keyframes morph{0%,100%{border-radius:50%}33%{border-radius:56% 44% 52% 48%/46% 54% 46% 54%}66%{border-radius:46% 54% 44% 56%/54% 46% 56% 44%}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes throb{from{transform:scale(.95)}to{transform:scale(1.07)}}
.ring{position:absolute;left:50%;top:50%;width:var(--s);height:var(--s);margin:calc(var(--s) / -2) 0 0 calc(var(--s) / -2);transform:var(--t);transform-style:preserve-3d;}
.spin{position:relative;width:100%;height:100%;border-radius:50%;border:1px solid rgba(255,255,255,.22);animation:spin var(--d) linear infinite var(--dir,normal);}
.bead{position:absolute;left:50%;top:50%;width:15px;height:15px;margin:-7px 0 0 -7px;border-radius:50%;transform:rotate(var(--a)) translateX(var(--r));
 background:radial-gradient(circle at 30% 28%,#fff,rgba(255,255,255,.55) 30%,var(--c2) 85%);box-shadow:0 0 14px var(--c1);}
.stage.scan .spin{animation-duration:3.5s;}
.stage.scan .orb{animation:morph 2s ease-in-out infinite,throb .7s ease-in-out infinite alternate;}
div[data-testid="stVerticalBlockBorderWrapper"]{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14)!important;border-radius:18px;}
.stTextInput input,.stTextArea textarea{background:rgba(255,255,255,.06)!important;color:#fff!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:10px!important;}
.stTextInput input:focus,.stTextArea textarea:focus{border-color:#a78bfa!important;box-shadow:0 0 0 2px rgba(167,139,250,.35)!important;}
.stButton>button{border-radius:10px;border:1px solid rgba(255,255,255,.28);background:transparent;color:#fff;font-weight:700;transition:transform .15s,box-shadow .15s;}
.stButton>button:hover{transform:translateY(-2px);border-color:#a78bfa;color:#fff;}
.stButton>button[kind="primary"]{background:#7c3aed;border-color:#7c3aed;padding:.65rem 1rem;font-size:1.05rem;}
.stButton>button[kind="primary"]:hover{box-shadow:0 8px 30px rgba(124,58,237,.6);}
.result{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.14);border-radius:18px;padding:26px 28px;margin-top:18px;}
.verdict{font:700 2.3rem 'Space Grotesk',sans-serif;color:var(--vc);text-shadow:0 0 30px var(--vc);animation:pop .55s cubic-bezier(.2,1.5,.4,1) both;}
@keyframes pop{from{opacity:0;transform:scale(1.35)}to{opacity:1;transform:scale(1)}}
.result h3{font:700 1.15rem 'Space Grotesk',sans-serif;color:#fff;margin:10px 0 4px;}
.result p{margin:0 0 18px;color:#b9b5d6;}
.meter{position:relative;height:10px;border-radius:99px;background:linear-gradient(90deg,#14b8a6,#eab308,#e11d48);margin:10px 0 6px;}
.dot{position:absolute;top:50%;left:var(--w);width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 0 18px #fff;transform:translate(-50%,-50%);animation:slide 1.3s cubic-bezier(.2,1,.3,1) .4s both;}
@keyframes slide{from{left:0%}to{left:var(--w)}}
.scale{display:flex;justify-content:space-between;font-size:.82rem;color:#8c88ad;}
.chip{display:inline-block;border:1px solid #fda4af;color:#fda4af;border-radius:99px;padding:4px 13px;margin:6px 7px 0 0;font-size:.88rem;}
.chip.ok{border-color:#5eead4;color:#5eead4;}
.note{font-size:.8rem;color:#8c88ad;margin-top:16px;}
@media (max-width:640px){.headline{font-size:1.9rem;max-width:230px}.blurb{display:none}}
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


PAL = {
    "idle": ("#e9d5ff", "#9333ea", "#2e1065", "rgba(147,51,234,.55)"),
    "fake": ("#fecdd3", "#e11d48", "#4c0519", "rgba(225,29,72,.55)"),
    "real": ("#99f6e4", "#0d9488", "#042f2e", "rgba(13,148,136,.55)"),
}


def stage(mode="idle", n=7):
    c1, c2, c3, glow = PAL.get(mode, PAL["idle"])
    n1 = (n + 1) // 2
    n2 = max(n - n1, 1)

    def beads(count, r):
        return "".join(
            f'<i class="bead" style="--a:{round(360 * i / count)}deg;--r:{r}px"></i>'
            for i in range(count))

    scan = " scan" if mode == "scan" else ""
    return flat(f"""
    <div class="nav"><b>JobGuard.</b><span>Fake job detector</span></div>
    <div class="stage{scan}" style="--c1:{c1};--c2:{c2};--c3:{c3};--glow:{glow}">
    <div class="orb"></div>
    <div class="ring" style="--s:480px;--t:rotateX(74deg) rotateZ(-20deg);--d:22s"><div class="spin">{beads(n1, 240)}</div></div>
    <div class="ring" style="--s:390px;--t:rotateX(74deg) rotateZ(24deg);--d:30s;--dir:reverse"><div class="spin">{beads(n2, 195)}</div></div>
    <h1 class="headline">Spot fake jobs before they spot you.</h1>
    <p class="blurb">Paste a posting. The model reads it, and every red flag it finds starts to orbit.</p>
    </div>""")


stage_slot = st.empty()
stage_slot.markdown(stage(), unsafe_allow_html=True)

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

result_slot = st.empty()

if go:
    s = st.session_state
    if not s.desc.strip():
        st.warning("Add a job description first.")
        st.stop()

    stage_slot.markdown(stage("scan"), unsafe_allow_html=True)
    result_slot.markdown('<div class="result"><p style="margin:0">Reading the posting and '
                         'checking it for scam patterns...</p></div>', unsafe_allow_html=True)
    time.sleep(1.8)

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

    stage_slot.markdown(stage("fake" if fake else "real", max(3, len(flags))),
                        unsafe_allow_html=True)

    color = "#fb7185" if fake else "#5eead4"
    word = "Likely fake" if fake else "Likely real"
    head = ("This posting matches patterns found in scam listings." if fake
            else "No strong scam patterns found.")
    sub = ("Do not share personal details or pay any fee. Check the company independently."
           if fake else "Still confirm the company and the recruiter before sharing personal details.")
    chips = "".join(f'<span class="chip">{f}</span>' for f in flags) or \
        '<span class="chip ok">No common red flags found</span>'

    result_slot.markdown(flat(f"""
    <div class="result" style="--vc:{color}">
    <div class="verdict">{word}</div>
    <h3>{head}</h3><p>{sub}</p>
    <div class="meter"><div class="dot" style="--w:{pct}%"></div></div>
    <div class="scale"><span>Low risk</span><span>High risk</span></div>
    <div style="margin-top:14px">{chips}</div>
    <div class="note">The marker shows the model's raw score on a visual scale. It is not a probability.
    Red flags are simple rule checks shown for context. This is an educational tool, not a guarantee.</div>
    </div>"""), unsafe_allow_html=True)
