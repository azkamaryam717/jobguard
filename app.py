import math
import re
import time

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="JobGuard", page_icon="🛡️", layout="wide")

LIMIT_USD_MONTH = 40000  # about PKR 11.2 million a month
RATE_TO_USD = {"USD": 1.0, "PKR": 1 / 280, "EUR": 1.08, "GBP": 1.27,
               "CAD": 0.73, "AUD": 0.65, "AED": 0.2723, "INR": 0.012}
PERIOD_TO_MONTH = {"Hour": 160, "Day": 22, "Week": 52 / 12, "Month": 1, "Year": 1 / 12}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;500;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:#04070f radial-gradient(ellipse at 50% 30%,rgba(79,70,229,.28),transparent 60%);}
#MainMenu,footer,header{visibility:hidden;}
.block-container{max-width:1320px;padding:.7rem 1.2rem 0;zoom:.9;}
div[data-testid="stVerticalBlock"]{gap:.45rem;}
label p,[data-testid="stWidgetLabel"] p,.stCheckbox p,.stMarkdown p{color:#d6e2f5!important;font-size:.82rem!important;}
.brand{display:flex;justify-content:space-between;align-items:center;}
.brand b{font:700 1.35rem 'Space Grotesk',sans-serif;color:#fff;}
.brand span{color:#93a4c0;font-size:.85rem;}
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid rgba(255,255,255,.12);}
.stTabs [data-baseweb="tab"] p{color:#93a4c0!important;font-weight:700;font-size:.95rem!important;}
.stTabs [aria-selected="true"] p{color:#fff!important;}
.stage{position:relative;height:445px;perspective:900px;overflow:hidden;}
.headline{position:absolute;top:0;left:0;right:0;text-align:center;z-index:4;margin:0;font:700 1.55rem/1.1 'Space Grotesk',sans-serif;letter-spacing:-.01em;color:#fff;}
.orb{position:absolute;left:50%;top:44%;width:190px;height:190px;margin:-95px 0 0 -95px;border-radius:50%;
 background:radial-gradient(circle at 35% 30%,var(--c1),var(--c2) 48%,var(--c3) 100%);
 box-shadow:0 0 100px 24px var(--glow),inset -16px -20px 50px rgba(0,0,0,.45);animation:morph 9s ease-in-out infinite;}
.orb::after{content:"";position:absolute;inset:0;border-radius:inherit;mix-blend-mode:overlay;
 background:conic-gradient(from 0deg,rgba(255,255,255,.6),transparent 20%,rgba(255,255,255,.35) 42%,transparent 62%,rgba(255,255,255,.5) 82%,transparent);animation:spin 14s linear infinite;}
@keyframes morph{0%,100%{border-radius:50%}33%{border-radius:56% 44% 52% 48%/46% 54% 46% 54%}66%{border-radius:46% 54% 44% 56%/54% 46% 56% 44%}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes throb{from{transform:scale(.95)}to{transform:scale(1.07)}}
.ring{position:absolute;left:50%;top:44%;width:var(--s);height:var(--s);margin:calc(var(--s) / -2) 0 0 calc(var(--s) / -2);transform:var(--t);transform-style:preserve-3d;}
.spin{position:relative;width:100%;height:100%;border-radius:50%;border:1px solid rgba(255,255,255,.22);animation:spin var(--d) linear infinite var(--dir,normal);}
.bead{position:absolute;left:50%;top:50%;width:13px;height:13px;margin:-6px 0 0 -6px;border-radius:50%;transform:rotate(var(--a)) translateX(var(--r));
 background:radial-gradient(circle at 30% 28%,#fff,rgba(255,255,255,.55) 30%,var(--c2) 85%);box-shadow:0 0 12px var(--c1);}
.stage.scan .spin{animation-duration:3.5s;}
.stage.scan .orb{animation:morph 2s ease-in-out infinite,throb .7s ease-in-out infinite alternate;}
.vbox{position:absolute;left:0;right:0;bottom:0;text-align:center;z-index:4;}
.verdict{font:700 1.9rem 'Space Grotesk',sans-serif;color:var(--vc);text-shadow:0 0 26px var(--vc);animation:pop .55s cubic-bezier(.2,1.5,.4,1) both;}
@keyframes pop{from{opacity:0;transform:scale(1.3)}to{opacity:1;transform:scale(1)}}
.vsub{color:#a8b7d1;font-size:.85rem;margin:2px auto 8px;max-width:420px;}
.meter{position:relative;height:8px;width:300px;margin:0 auto;border-radius:99px;background:linear-gradient(90deg,#14b8a6,#eab308,#e11d48);}
.dot{position:absolute;top:50%;left:var(--w);width:18px;height:18px;border-radius:50%;background:#fff;box-shadow:0 0 16px #fff;transform:translate(-50%,-50%);animation:slide 1.3s cubic-bezier(.2,1,.3,1) .4s both;}
@keyframes slide{from{left:0%}to{left:var(--w)}}
.glass{background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.13);border-radius:16px;padding:14px 16px;}
.glass h4{font:700 .95rem 'Space Grotesk',sans-serif;color:#fff;margin:0 0 10px;}
.sig{display:flex;justify-content:space-between;align-items:center;padding:5px 10px;border-radius:9px;background:rgba(255,255,255,.04);margin-bottom:5px;font-size:.8rem;color:#c9d6ec;animation:fade .4s both;animation-delay:calc(var(--i) * 60ms);}
@keyframes fade{from{opacity:0;transform:translateX(12px)}to{opacity:1;transform:none}}
.sig i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px;background:currentColor;}
.sig em{font-style:normal;font-weight:700;}
.wait{color:#64748b}.ok{color:#2dd4bf}.warn{color:#fbbf24}.bad{color:#fb7185}
.tiles{display:flex;gap:10px;margin-top:4px;}
.tile{flex:1;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.13);border-radius:14px;padding:9px 14px;}
.tile small{display:block;color:#93a4c0;font-size:.72rem;}
.tile b{font:700 1.15rem 'Space Grotesk',sans-serif;color:#fff;}
div[data-testid="stVerticalBlockBorderWrapper"]{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14)!important;border-radius:16px;}
.stTextInput input,.stTextArea textarea,.stNumberInput input,div[data-baseweb="select"]>div{background:rgba(255,255,255,.06)!important;color:#fff!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:9px!important;}
.stButton>button{border-radius:10px;border:1px solid rgba(255,255,255,.28);background:transparent;color:#fff;font-weight:700;}
.stButton>button:hover{border-color:#38bdf8;color:#fff;transform:translateY(-1px);}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#4f46e5,#0ea5e9);border:0;}
.stButton>button[kind="primary"]:hover{box-shadow:0 8px 28px rgba(14,165,233,.5);}
.bar{height:6px;border-radius:9px;background:#38bdf8;}
table.t{width:100%;border-collapse:collapse;font-size:.85rem;color:#d6e2f5;}
table.t th{color:#93a4c0;font-weight:500;text-align:left;padding:6px 4px;}
table.t td{padding:7px 4px;border-top:1px solid rgba(255,255,255,.08);}
.step b{font:700 1.6rem 'Space Grotesk',sans-serif;color:#38bdf8;}
.step p{color:#c9d6ec!important;margin:4px 0 0;}
.glass ul{color:#c9d6ec;font-size:.85rem;padding-left:18px;margin:0;}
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
    "idle": ("#bae6fd", "#4f46e5", "#1e1b4b", "rgba(79,70,229,.6)"),
    "high": ("#fecdd3", "#e11d48", "#4c0519", "rgba(225,29,72,.55)"),
    "review": ("#fde68a", "#d97706", "#451a03", "rgba(217,119,6,.55)"),
    "low": ("#99f6e4", "#0d9488", "#042f2e", "rgba(13,148,136,.55)"),
}
LEVELS = {
    "high": ("High risk", "#fb7185", "Strong scam signs found. Do not share personal details or pay any fee."),
    "review": ("Needs a closer look", "#fbbf24", "Some warning signs found. Check the company and recruiter first."),
    "low": ("No strong warning signs", "#5eead4", "Nothing stood out. Still confirm the company before sharing details."),
}


def stage(mode="idle", n=7, word="Ready when you are", color="#7dd3fc",
          sub="Paste a posting on the left and press Check.", pct=None):
    c1, c2, c3, glow = PAL.get(mode, PAL["idle"])
    n1, n2 = (n + 1) // 2, max(n // 2, 1)

    def beads(count, r):
        return "".join(f'<i class="bead" style="--a:{round(360 * i / count)}deg;--r:{r}px"></i>'
                       for i in range(count))

    meter = f'<div class="meter"><div class="dot" style="--w:{pct}%"></div></div>' if pct is not None else ""
    return flat(f"""
    <div class="stage{' scan' if mode == 'scan' else ''}" style="--c1:{c1};--c2:{c2};--c3:{c3};--glow:{glow}">
    <h1 class="headline">Spot fake jobs before they spot you.</h1>
    <div class="orb"></div>
    <div class="ring" style="--s:400px;--t:rotateX(74deg) rotateZ(-20deg);--d:22s"><div class="spin">{beads(n1, 200)}</div></div>
    <div class="ring" style="--s:320px;--t:rotateX(74deg) rotateZ(24deg);--d:30s;--dir:reverse"><div class="spin">{beads(n2, 160)}</div></div>
    <div class="vbox" style="--vc:{color}"><div class="verdict">{word}</div><div class="vsub">{sub}</div>{meter}</div>
    </div>""")


LABELS = ["Company profile", "Salary range", "Requirements", "Description length", "Urgency language",
          "Money promises", "Contact route", "Fee request", "Bank or ID request", "Pay realism", "ML model"]
WAIT_TEXT = ["Waiting"] * len(LABELS)


def signals(rows):
    out = "".join(
        f'<div class="sig {st_}" style="--i:{i}"><span><i></i>{lab}</span><em>{det}</em></div>'
        for i, (lab, st_, det) in enumerate(rows))
    return flat(f'<div class="glass"><h4>Signal scan</h4>{out}</div>')


IDLE_ROWS = [(lab, "wait", "Waiting") for lab in LABELS]


def tiles(n):
    items = [("Model", "Linear SVM"), ("F1 score", "0.84"), ("PR-AUC", "0.91"),
             ("Trained on", "17,599 postings"), ("Checked this session", str(n))]
    return flat('<div class="tiles">' + "".join(
        f'<div class="tile"><small>{a}</small><b>{b}</b></div>' for a, b in items) + "</div>")


def is_junk(text):
    t = text.strip()
    words = re.findall(r"[A-Za-z]+", t)
    if len(t) < 40 or len(words) < 8:
        return True
    if len({w.lower() for w in words}) / len(words) < 0.4:
        return True
    if sum(c.isalpha() for c in t) / len(t) < 0.5 or re.search(r"(.)\1{5,}", t):
        return True
    return sum(bool(re.search(r"[aeiouy]", w.lower())) for w in words) / len(words) < 0.7


def monthly_usd(amount, cur, per):
    return amount * RATE_TO_USD[cur] * PERIOD_TO_MONTH[per]


def check_salary(cur, lo, hi, per):
    if lo == 0 and hi == 0:
        return None, False, 0
    if lo < 0 or hi < 0:
        return "Salary cannot be negative.", False, 0
    if lo == 0 or hi == 0:
        return "Enter both a minimum and a maximum, or leave both at 0.", False, 0
    if lo > hi:
        return "The minimum salary is higher than the maximum.", False, 0
    return None, True, monthly_usd(hi, cur, per)


FEE_RE = re.compile(
    r"(registration|application|processing|training|security|joining|admission|verification|uniform|equipment|kit)\s+(fee|fees|charges?|deposit)"
    r"|pay\s+(a|an|the)?\s*(small\s+)?(fee|deposit)|refundable\s+(fee|deposit)"
    r"|(send|transfer|deposit)\s+(money|funds|payment)|upfront\s+(fee|payment)|pay\s+(before|to)\s+(you\s+)?(start|apply|join)")
BANK_RE = re.compile(
    r"bank\s+(account|details|login|info)|account\s+number|credit\s+card|debit\s+card|card\s+(number|details)"
    r"|\bcvv\b|\biban\b|routing\s+number|social\s+security|\bssn\b|passport\s+(number|copy)|\bcnic\b|online\s+banking")
PAY_RE = re.compile(
    r"(?<![a-z])(\$|usd|pkr|rs\.?|£|€)\s?(\d[\d,]*(?:\.\d+)?)\s?(k|m|lakh|lac)?\s*(?:usd|pkr)?\s*"
    r"(?:/|per\s|a\s|each\s)?\s*(hour(?:ly)?|hr|day|daily|week(?:ly)?|month(?:ly)?|year(?:ly)?|annum)", re.I)
SYM = {"$": "USD", "usd": "USD", "pkr": "PKR", "rs": "PKR", "rs.": "PKR", "£": "GBP", "€": "EUR"}
MULT = {"k": 1e3, "m": 1e6, "lakh": 1e5, "lac": 1e5}


def period_of(word):
    w = word.lower()
    for key, name in (("hour", "Hour"), ("hr", "Hour"), ("day", "Day"), ("week", "Week"),
                      ("month", "Month"), ("year", "Year"), ("annum", "Year")):
        if w.startswith(key):
            return name
    return "Month"


def pay_in_text(text):
    top = 0.0
    for m in PAY_RE.finditer(text):
        cur = SYM.get(m.group(1).lower())
        if cur:
            amt = float(m.group(2).replace(",", "")) * MULT.get((m.group(3) or "").lower(), 1)
            top = max(top, monthly_usd(amt, cur, period_of(m.group(4))))
    return top


DEFAULTS = dict(title="", profile="", desc="", req="", ben="", cur="USD", per="Month",
                smin=0.0, smax=0.0, remote=False, logo=False, quest=False, checked=0)
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def load_scam():
    st.session_state.update(
        title="Data Entry Agent, Work From Home", profile="",
        desc=("URGENT hiring! Earn big money from home, no experience needed. Start today, "
              "limited positions. A small registration fee is required. Contact us on "
              "WhatsApp +1 555 010 2030 or email hr.recruit@gmail.com to apply."),
        req="", ben="", cur="USD", per="Month", smin=0.0, smax=0.0,
        remote=True, logo=False, quest=False)


def load_real():
    st.session_state.update(
        title="Accounts Payable Specialist",
        profile="Northwind Logistics is a regional freight company with 400 employees and offices in three cities.",
        desc=("We are hiring an Accounts Payable Specialist to process vendor invoices, reconcile monthly "
              "statements and support the quarterly close. You will work with the finance team and report to the Controller."),
        req="Bachelor's degree in accounting or finance. 2 years of AP experience. Excel proficiency.",
        ben="Health insurance, paid leave, annual bonus.",
        cur="USD", per="Year", smin=52000.0, smax=60000.0, remote=False, logo=True, quest=True)


st.markdown('<div class="brand"><b>JobGuard.</b><span>Supervised ML fake job posting detector</span></div>',
            unsafe_allow_html=True)
tab_detect, tab_model, tab_how = st.tabs(["Detector", "Model insights", "How it works"])

with tab_detect:
    left, mid, right = st.columns([1, 1.25, 0.95], gap="medium")
    with left:
        with st.container(border=True):
            st.text_input("Job title", key="title")
            st.text_area("Job description", key="desc", height=100)
            st.text_area("Company profile (empty if none)", key="profile", height=68)
            st.text_area("Requirements (empty if none)", key="req", height=68)
            s1, s2, s3, s4 = st.columns(4)
            s1.selectbox("Currency", list(RATE_TO_USD), key="cur")
            s2.selectbox("Per", list(PERIOD_TO_MONTH), key="per")
            s3.number_input("Min", step=1000.0, format="%.0f", key="smin")
            s4.number_input("Max", step=1000.0, format="%.0f", key="smax")
            c1, c2, c3 = st.columns(3)
            c1.checkbox("Remote", key="remote")
            c2.checkbox("Logo", key="logo")
            c3.checkbox("Questions", key="quest")
            with st.expander("More details"):
                st.text_area("Benefits", key="ben", height=68)
            go = st.button("Check this posting", type="primary", use_container_width=True)
    with mid:
        stage_slot = st.empty()
        stage_slot.markdown(stage(), unsafe_allow_html=True)
        e1, e2 = st.columns(2)
        e1.button("Load a scam example", on_click=load_scam, use_container_width=True)
        e2.button("Load a real example", on_click=load_real, use_container_width=True)
    with right:
        sig_slot = st.empty()
        sig_slot.markdown(signals(IDLE_ROWS), unsafe_allow_html=True)
    tiles_slot = st.empty()
    tiles_slot.markdown(tiles(st.session_state.checked), unsafe_allow_html=True)

with tab_model:
    m1, m2, m3 = st.columns([1.5, 1, 1.1], gap="medium")
    models = [("LogReg, text only", .72, .85, .78, .89), ("Random Forest", .99, .59, .74, .91),
              ("Linear SVM (final, 5-fold CV)", .84, .83, .84, .91)]
    rows = "".join(f'<tr><td>{n}</td><td>{p:.2f}</td><td>{r:.2f}</td><td>{f:.2f}</td><td>{a:.2f}</td>'
                   f'<td style="width:22%"><div class="bar" style="width:{f * 100:.0f}%"></div></td></tr>'
                   for n, p, r, f, a in models)
    m1.markdown(flat(f"""<div class="glass"><h4>Model comparison (fake class)</h4><table class="t">
    <tr><th>Model</th><th>Prec.</th><th>Recall</th><th>F1</th><th>PR-AUC</th><th>F1 bar</th></tr>{rows}</table></div>"""),
                unsafe_allow_html=True)
    m2.markdown(flat("""<div class="glass"><h4>SVM confusion matrix (test split)</h4>
    <table class="t"><tr><th></th><th>Pred real</th><th>Pred fake</th></tr>
    <tr><td>Actual real</td><td>3325</td><td>24</td></tr><tr><td>Actual fake</td><td>25</td><td>146</td></tr></table>
    <p style="color:#93a4c0;font-size:.78rem;margin-top:8px">Missing a scam (25) is the costly mistake.</p></div>"""),
                unsafe_allow_html=True)
    m3.markdown(flat("""<div class="glass"><h4>Limitations</h4><ul>
    <li>Old dataset with only 856 fake postings</li><li>Repeated scam campaigns can leak into training</li>
    <li>New scam styles may be missed</li><li>Added scam features did not improve CV scores</li></ul></div>"""),
                unsafe_allow_html=True)

with tab_how:
    steps = [("1", "Paste", "Enter the posting text, salary and a few details."),
             ("2", "Validate", "Junk text and impossible salaries are rejected first."),
             ("3", "Vectorize", "TF-IDF turns the text into numbers, with extra features."),
             ("4", "Classify", "A Linear SVM scores how close it is to known fake postings."),
             ("5", "Combine", "Rule checks and the score give one of three risk levels.")]
    for col, (n, t, d) in zip(st.columns(5, gap="small"), steps):
        col.markdown(flat(f'<div class="glass step"><b>{n}</b><h4>{t}</h4><p>{d}</p></div>'),
                     unsafe_allow_html=True)

if go:
    s = st.session_state
    warn_color = "#fbbf24"
    if is_junk(s.desc):
        stage_slot.markdown(stage("review", 3, "Add a real description", warn_color,
                                  "Write a few sentences about the role, duties and requirements."),
                            unsafe_allow_html=True)
        st.stop()
    err, has_salary, salary_month = check_salary(s.cur, s.smin, s.smax, s.per)
    if err:
        stage_slot.markdown(stage("review", 3, "Check the salary", warn_color, err), unsafe_allow_html=True)
        st.stop()

    stage_slot.markdown(stage("scan", 7, "Scanning posting", "#7dd3fc", "Running the model and the scam checks..."),
                        unsafe_allow_html=True)
    sig_slot.markdown(signals([(lab, "wait", "Scanning") for lab in LABELS]), unsafe_allow_html=True)
    time.sleep(1.8)

    text = " ".join([s.title, s.profile, s.desc, s.req, s.ben])
    low = text.lower()
    row = pd.DataFrame([{
        "text": text, "no_company_profile": int(s.profile.strip() == ""),
        "no_salary": int(not has_salary), "no_requirements": int(s.req.strip() == ""),
        "desc_length": len(s.desc), "telecommuting": int(s.remote),
        "has_company_logo": int(s.logo), "has_questions": int(s.quest)}])
    score = float(model.decision_function(row)[0])
    text_pay = pay_in_text(low)
    pay_bad = (has_salary and salary_month > LIMIT_USD_MONTH) or text_pay > LIMIT_USD_MONTH

    def flag(cond, bad_text, level="warn"):
        return (level, bad_text) if cond else ("ok", "Clear")

    checks = [
        flag(not s.profile.strip(), "Missing"),
        flag(not has_salary, "Not listed"),
        flag(not s.req.strip(), "Missing"),
        flag(len(s.desc) < 300, "Short"),
        flag(bool(re.search(r"urgent|immediately|asap|hiring now|start today|limited positions", low)), "Found"),
        flag(bool(re.search(r"earn|commission|unlimited|weekly pay|no experience", low)), "Found"),
        flag(bool(re.search(r"@|whatsapp|telegram|\+?\d[\d\s\-]{8,}\d", low)), "Chat, email or phone"),
        flag(bool(FEE_RE.search(low)), "Asks for money", "bad"),
        flag(bool(BANK_RE.search(low)), "Asks for details", "bad"),
        flag(bool(pay_bad), "Above USD 40,000 a month", "bad"),
        ("bad", "Looks fake") if score > 0.5 else ("warn", "Leans fake") if score > 0 else ("ok", "Looks real"),
    ]
    rule_bad = sum(c[0] == "bad" for c in checks[7:10])
    weak = sum(c[0] == "warn" for c in checks[:7])
    if rule_bad or score > 0.5 or (score > 0 and weak >= 4):
        level = "high"
    elif score > 0 or weak >= 3:
        level = "review"
    else:
        level = "low"

    pct = round(100 / (1 + math.exp(-2.5 * score)))
    pct = max(pct, 85) if level == "high" else min(max(pct, 40), 70) if level == "review" else min(pct, 35)
    word, color, sub = LEVELS[level]
    flagged = sum(c[0] != "ok" for c in checks)

    sig_slot.markdown(signals([(LABELS[i], c[0], c[1]) for i, c in enumerate(checks)]), unsafe_allow_html=True)
    stage_slot.markdown(stage(level, max(3, flagged), word, color, sub, pct), unsafe_allow_html=True)
    s.checked += 1
    tiles_slot.markdown(tiles(s.checked), unsafe_allow_html=True)
