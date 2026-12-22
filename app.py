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
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap');
:root{--ink:#0b1b33;--muted:#5b6b85;--line:#dbe3ef;--card:#fff;--blue:#2563eb;--accent:#2563eb;}
html,body,[class*="css"]{font-family:'Plus Jakarta Sans',sans-serif;color:var(--ink);}
.stApp{color-scheme:light;background:radial-gradient(ellipse at 50% 12%,#cfe0ff,transparent 55%),#f3f6fb;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{max-width:100%!important;padding:0 3vw 2rem!important;}
div[data-testid="stVerticalBlock"]{gap:.6rem;}
label p,[data-testid="stWidgetLabel"] p,.stCheckbox p,.stMarkdown p{color:var(--ink)!important;font-size:.84rem!important;}
.nav{display:flex;justify-content:space-between;align-items:center;padding:20px 0 6px;}
.nav b{font-weight:800;font-size:1.4rem;letter-spacing:-.02em;}
.nav .links a{color:var(--muted);text-decoration:none;font-weight:500;margin:0 18px;font-size:.92rem;}
.nav .links a:hover{color:var(--ink);}
.nav .cta{background:var(--ink);color:#fff;text-decoration:none;font-weight:700;font-size:.9rem;padding:10px 20px;border-radius:99px;}
.stage{position:relative;height:clamp(520px,68vh,700px);display:flex;flex-direction:column;overflow:hidden;--o:clamp(170px,24vh,250px);}
.scene{position:relative;flex:1;min-height:0;perspective:1000px;}
.headline{text-align:center;margin:6px 0 0;font-weight:800;font-size:clamp(1.5rem,2.6vw,2.5rem);line-height:1.1;letter-spacing:-.03em;color:var(--ink);}
.sub{text-align:center;color:var(--muted);font-size:.95rem;margin:6px 0 0;}
.orb{position:absolute;left:50%;top:50%;width:var(--o);height:var(--o);margin:calc(var(--o) / -2) 0 0 calc(var(--o) / -2);border-radius:50%;
 background:radial-gradient(circle at 35% 30%,var(--c1),var(--c2) 36%,var(--c3) 100%);
 box-shadow:0 30px 80px -10px var(--glow),inset -18px -26px 60px rgba(0,0,0,.5);animation:morph 9s ease-in-out infinite;}
.orb::after{content:"";position:absolute;inset:0;border-radius:inherit;mix-blend-mode:soft-light;
 background:conic-gradient(from 0deg,rgba(255,255,255,.5),transparent 25%,rgba(255,255,255,.3) 50%,transparent 75%,rgba(255,255,255,.5));animation:spin 14s linear infinite;}
@keyframes morph{0%,100%{border-radius:50%}33%{border-radius:56% 44% 52% 48%/46% 54% 46% 54%}66%{border-radius:46% 54% 44% 56%/54% 46% 56% 44%}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes throb{from{transform:scale(.95)}to{transform:scale(1.07)}}
.ring{position:absolute;left:50%;top:50%;width:var(--s);height:var(--s);margin:calc(var(--s) / -2) 0 0 calc(var(--s) / -2);transform:var(--t);transform-style:preserve-3d;}
.spin{position:relative;width:100%;height:100%;border-radius:50%;border:1px solid rgba(11,27,51,.18);animation:spin var(--d) linear infinite var(--dir,normal);}
.bead{position:absolute;left:50%;top:50%;width:17px;height:17px;margin:-8px 0 0 -8px;border-radius:50%;transform:rotate(var(--a)) translateX(var(--r));
 background:radial-gradient(circle at 30% 28%,#fff,var(--c1) 40%,var(--c2) 95%);box-shadow:0 4px 10px rgba(11,27,51,.35);}
.stage.scan .spin{animation-duration:3.5s;}
.stage.scan .orb{animation:morph 2s ease-in-out infinite,throb .7s ease-in-out infinite alternate;}
.vbox{text-align:center;padding:4px 0 6px;}
.verdict{font-weight:800;font-size:1.9rem;letter-spacing:-.02em;color:var(--vc);animation:pop .55s cubic-bezier(.2,1.5,.4,1) both;}
@keyframes pop{from{opacity:0;transform:scale(1.3)}to{opacity:1;transform:scale(1)}}
.vsub{color:var(--muted);font-size:.88rem;margin:2px auto 8px;max-width:440px;}
.meter{position:relative;height:8px;width:min(320px,70%);margin:0 auto;border-radius:99px;background:linear-gradient(90deg,#16a34a,#eab308,#dc2626);}
.dot{position:absolute;top:50%;left:var(--w);width:20px;height:20px;border-radius:50%;background:#fff;border:3px solid var(--ink);transform:translate(-50%,-50%);animation:slide 1.3s cubic-bezier(.2,1,.3,1) .4s both;}
@keyframes slide{from{left:0%}to{left:var(--w)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px 18px;box-shadow:0 10px 30px rgba(15,23,42,.06);}
.card h4{font-weight:800;font-size:1rem;margin:0 0 10px;}
.sig{display:flex;justify-content:space-between;align-items:center;padding:6px 11px;border-radius:10px;background:#f1f5f9;margin-bottom:5px;font-size:.82rem;color:var(--ink);animation:fade .4s both;animation-delay:calc(var(--i) * 60ms);}
@keyframes fade{from{opacity:0;transform:translateX(12px)}to{opacity:1;transform:none}}
.sig i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:9px;background:currentColor;}
.sig span{color:var(--ink);}
.sig em{font-style:normal;font-weight:700;}
.wait{color:#94a3b8}.ok{color:#16a34a}.warn{color:#d97706}.bad{color:#dc2626}
.tiles{display:flex;gap:14px;margin:6px 0 10px;}
.tile{flex:1;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 18px;box-shadow:0 8px 24px rgba(15,23,42,.05);}
.tile small{display:block;color:var(--muted);font-size:.75rem;font-weight:500;}
.tile b{font-weight:800;font-size:1.3rem;}
div[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card);border:1px solid var(--line)!important;border-radius:18px;box-shadow:0 10px 30px rgba(15,23,42,.06);}
.stTextInput input,.stTextArea textarea,.stNumberInput input,div[data-baseweb="select"]>div{background:#fff!important;color:var(--ink)!important;border:1px solid var(--line)!important;border-radius:10px!important;}
div[data-baseweb="select"] *{color:var(--ink)!important;}
.stTextInput input:focus,.stTextArea textarea:focus{border-color:var(--blue)!important;box-shadow:0 0 0 2px rgba(37,99,235,.25)!important;}
.stButton>button{border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--ink);font-weight:700;}
.stButton>button:hover{border-color:var(--blue);color:var(--blue);transform:translateY(-1px);}
.stButton>button[kind="primary"]{background:var(--accent);border:0;color:#fff;padding:.6rem 1rem;}
.stButton>button[kind="primary"]:hover{color:#fff;box-shadow:0 10px 26px rgba(37,99,235,.45);}
.eyebrow{color:var(--blue);font-weight:800;font-size:.78rem;letter-spacing:.08em;margin:46px 0 4px;}
.sec{font-weight:800;font-size:2rem;letter-spacing:-.02em;margin:0 0 14px;}
.step b{font-weight:800;font-size:1.7rem;color:var(--blue);}
.step p{color:var(--muted)!important;margin:2px 0 0;}
.bar{height:6px;border-radius:9px;background:var(--blue);}
table.t{width:100%;border-collapse:collapse;font-size:.86rem;}
table.t th{color:var(--muted);font-weight:500;text-align:left;padding:6px 4px;}
table.t td{padding:8px 4px;border-top:1px solid var(--line);}
.card ul{color:var(--ink);font-size:.88rem;padding-left:18px;margin:0;line-height:1.6;}
.foot{margin-top:40px;padding:22px 0;border-top:1px solid var(--line);display:flex;justify-content:space-between;color:var(--muted);font-size:.85rem;}
@media (max-width:760px){.nav .links{display:none}.tiles{flex-wrap:wrap}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

TINT = {  # light glow, page base, accent, border line
    "idle": ("#cfe0ff", "#f3f6fb", "#2563eb", "#dbe3ef"),
    "high": ("#fecaca", "#fff1f1", "#dc2626", "#fca5a5"),
    "review": ("#fde68a", "#fffbeb", "#d97706", "#fcd34d"),
    "low": ("#bbf7d0", "#f0fdf4", "#16a34a", "#86efac"),
}


def tint(level):
    a, b, acc, line = TINT[level]
    return (f"<style>.stApp{{--accent:{acc};--blue:{acc};--line:{line};"
            f"background:radial-gradient(ellipse at 50% 12%,{a},transparent 58%),{b}!important;}}</style>")


tint_slot = st.empty()
tint_slot.markdown(tint("idle"), unsafe_allow_html=True)


@st.cache_resource
def load_model():
    return joblib.load("job_fraud_model.joblib")


model = load_model()


def flat(html: str) -> str:
    return "".join(line.strip() for line in html.splitlines())


PAL = {
    "idle": ("#60a5fa", "#1d4ed8", "#0f172a", "rgba(37,99,235,.5)"),
    "high": ("#f87171", "#b91c1c", "#450a0a", "rgba(220,38,38,.5)"),
    "review": ("#fbbf24", "#b45309", "#431407", "rgba(245,158,11,.5)"),
    "low": ("#4ade80", "#15803d", "#052e16", "rgba(22,163,74,.5)"),
}
LEVELS = {
    "high": ("High risk", "#dc2626", "Strong scam signs found. Do not share personal details or pay any fee."),
    "review": ("Needs a closer look", "#d97706", "Some warning signs found. Check the company and recruiter first."),
    "low": ("No strong warning signs", "#15803d", "Nothing stood out. Still confirm the company before sharing details."),
}


def stage(mode="idle", n=7, word="Ready when you are", color="#2563eb",
          sub="Paste a posting on the left and press Check.", pct=None):
    c1, c2, c3, glow = PAL.get(mode, PAL["idle"])
    n1, n2 = (n + 1) // 2, max(n // 2, 1)

    def beads(count, f):
        return "".join(f'<i class="bead" style="--a:{round(360 * i / count)}deg;--r:calc(var(--o) * {f})"></i>'
                       for i in range(count))

    meter = f'<div class="meter"><div class="dot" style="--w:{pct}%"></div></div>' if pct is not None else ""
    return flat(f"""
    <div class="stage{' scan' if mode == 'scan' else ''}" style="--c1:{c1};--c2:{c2};--c3:{c3};--glow:{glow}">
    <h1 class="headline">Spot fake jobs before they spot you.</h1>
    <div class="sub">A supervised ML model and ten scam checks read the posting for you.</div>
    <div class="scene"><div class="orb"></div>
    <div class="ring" style="--s:calc(var(--o) * 2.1);--t:rotateX(68deg) rotateZ(-20deg);--d:22s"><div class="spin">{beads(n1, 1.05)}</div></div>
    <div class="ring" style="--s:calc(var(--o) * 1.7);--t:rotateX(68deg) rotateZ(24deg);--d:30s;--dir:reverse"><div class="spin">{beads(n2, .85)}</div></div></div>
    <div class="vbox" style="--vc:{color}"><div class="verdict">{word}</div><div class="vsub">{sub}</div>{meter}</div>
    </div>""")


LABELS = ["Company profile", "Salary range", "Requirements", "Description length", "Urgency language",
          "Money promises", "Contact route", "Fee request", "Bank or ID request", "Pay realism", "ML model"]
IDLE_ROWS = [(lab, "wait", "Waiting") for lab in LABELS]


def signals(rows):
    out = "".join(f'<div class="sig {s_}" style="--i:{i}"><span><i></i>{lab}</span><em>{det}</em></div>'
                  for i, (lab, s_, det) in enumerate(rows))
    return flat(f'<div class="card"><h4>Signal scan</h4>{out}</div>')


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


# ------------------------------------------------------------------ page
st.markdown(flat("""
<div class="nav"><b>JobGuard.</b>
<div class="links"><a href="#detector">Detector</a><a href="#how">How it works</a><a href="#model">Model results</a></div>
<a class="cta" href="#detector">Check a posting</a></div><div id="detector"></div>"""), unsafe_allow_html=True)

left, mid, right = st.columns([1, 1.35, 1], gap="large")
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

st.markdown('<div id="how"></div><div class="eyebrow">HOW IT WORKS</div><div class="sec">From pasted text to a risk level</div>',
            unsafe_allow_html=True)
steps = [("1", "Paste", "Enter the posting text, salary and a few details."),
         ("2", "Validate", "Junk text and impossible salaries are rejected first."),
         ("3", "Vectorize", "TF-IDF turns the text into numbers, with extra features."),
         ("4", "Classify", "A Linear SVM scores how close it is to known fake postings."),
         ("5", "Combine", "Rule checks and the score give one of three risk levels.")]
for col, (n, t, d) in zip(st.columns(5, gap="medium"), steps):
    col.markdown(flat(f'<div class="card step"><b>{n}</b><h4>{t}</h4><p>{d}</p></div>'), unsafe_allow_html=True)

st.markdown('<div id="model"></div><div class="eyebrow">MODEL RESULTS</div><div class="sec">How well it performs</div>',
            unsafe_allow_html=True)
m1, m2, m3 = st.columns([1.5, 1, 1.1], gap="medium")
models = [("LogReg, text only", .72, .85, .78, .89), ("Random Forest", .99, .59, .74, .91),
          ("Linear SVM (final, 5-fold CV)", .84, .83, .84, .91)]
rows = "".join(f'<tr><td>{n}</td><td>{p:.2f}</td><td>{r:.2f}</td><td>{f:.2f}</td><td>{a:.2f}</td>'
               f'<td style="width:20%"><div class="bar" style="width:{f * 100:.0f}%"></div></td></tr>'
               for n, p, r, f, a in models)
m1.markdown(flat(f"""<div class="card"><h4>Model comparison (fake class)</h4><table class="t">
<tr><th>Model</th><th>Prec.</th><th>Recall</th><th>F1</th><th>PR-AUC</th><th>F1 bar</th></tr>{rows}</table></div>"""),
            unsafe_allow_html=True)
m2.markdown(flat("""<div class="card"><h4>SVM confusion matrix (test split)</h4>
<table class="t"><tr><th></th><th>Pred real</th><th>Pred fake</th></tr>
<tr><td>Actual real</td><td>3325</td><td>24</td></tr><tr><td>Actual fake</td><td>25</td><td>146</td></tr></table>
<p style="color:#5b6b85;font-size:.8rem;margin-top:8px">Missing a scam (25) is the costly mistake.</p></div>"""),
            unsafe_allow_html=True)
m3.markdown(flat("""<div class="card"><h4>Limitations</h4><ul>
<li>Old dataset with only 856 fake postings</li><li>Repeated scam campaigns can leak into training</li>
<li>New scam styles may be missed</li><li>Added scam features did not improve CV scores</li></ul></div>"""),
            unsafe_allow_html=True)

st.markdown(flat("""<div class="foot"><span><b>JobGuard.</b> Semester machine learning project, supervised fake job posting detection.</span>
<span>Educational tool, not a guarantee. Dataset: EMSCAD.</span></div>"""), unsafe_allow_html=True)

# ------------------------------------------------------------------ analysis
if go:
    s = st.session_state
    warn_color = "#d97706"
    if is_junk(s.desc):
        tint_slot.markdown(tint("review"), unsafe_allow_html=True)
        stage_slot.markdown(stage("review", 3, "Add a real description", warn_color,
                                  "Write a few sentences about the role, duties and requirements."),
                            unsafe_allow_html=True)
        st.stop()
    err, has_salary, salary_month = check_salary(s.cur, s.smin, s.smax, s.per)
    if err:
        tint_slot.markdown(tint("review"), unsafe_allow_html=True)
        stage_slot.markdown(stage("review", 3, "Check the salary", warn_color, err), unsafe_allow_html=True)
        st.stop()

    stage_slot.markdown(stage("scan", 7, "Scanning posting", "#2563eb", "Running the model and the scam checks..."),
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
    tint_slot.markdown(tint(level), unsafe_allow_html=True)
    s.checked += 1
    tiles_slot.markdown(tiles(s.checked), unsafe_allow_html=True)
