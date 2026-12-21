import math
import re
import time

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="JobGuard", page_icon="🛡️", layout="wide")

# ---------------------------------------------------------------- settings
LIMIT_USD_MONTH = 40000  # about PKR 11.2 million a month
RATE_TO_USD = {"USD": 1.0, "PKR": 1 / 280, "EUR": 1.08, "GBP": 1.27,
               "CAD": 0.73, "AUD": 0.65, "AED": 0.2723, "INR": 0.012}
PERIOD_TO_MONTH = {"Hour": 160, "Day": 22, "Week": 52 / 12, "Month": 1, "Year": 1 / 12}
CURRENCIES = list(RATE_TO_USD)
PERIODS = list(PERIOD_TO_MONTH)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;500;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:#04070f radial-gradient(ellipse at 50% 0%,rgba(56,189,248,.20),transparent 55%);}
#MainMenu,footer,header{visibility:hidden;}
.block-container{max-width:1100px;padding-top:1.2rem;}
label p,[data-testid="stWidgetLabel"] p,.stCheckbox p,.stMarkdown p{color:#d6e2f5!important;}
.nav{display:flex;justify-content:space-between;align-items:center;padding:2px 0 6px;}
.nav b{font:700 1.3rem 'Space Grotesk',sans-serif;color:#fff;}
.nav span{color:#93a4c0;font-size:.9rem;}
.stage{position:relative;height:330px;perspective:800px;overflow:hidden;margin-bottom:12px;}
.headline{position:absolute;left:0;top:34px;max-width:330px;z-index:4;margin:0;font:700 2.2rem/1.05 'Space Grotesk',sans-serif;letter-spacing:-.02em;color:#fff;text-shadow:0 2px 24px #000;}
.blurb{position:absolute;right:0;bottom:10px;max-width:250px;z-index:4;margin:0;font-size:.9rem;line-height:1.45;color:#a8b7d1;}
.orb{position:absolute;left:50%;top:50%;width:170px;height:170px;margin:-85px 0 0 -85px;border-radius:50%;
 background:radial-gradient(circle at 35% 30%,var(--c1),var(--c2) 48%,var(--c3) 100%);
 box-shadow:0 0 90px 20px var(--glow),inset -14px -18px 44px rgba(0,0,0,.45);
 animation:morph 9s ease-in-out infinite;}
.orb::after{content:"";position:absolute;inset:0;border-radius:inherit;mix-blend-mode:overlay;
 background:conic-gradient(from 0deg,rgba(255,255,255,.6),transparent 20%,rgba(255,255,255,.35) 42%,transparent 62%,rgba(255,255,255,.5) 82%,transparent);
 animation:spin 14s linear infinite;}
@keyframes morph{0%,100%{border-radius:50%}33%{border-radius:56% 44% 52% 48%/46% 54% 46% 54%}66%{border-radius:46% 54% 44% 56%/54% 46% 56% 44%}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes throb{from{transform:scale(.95)}to{transform:scale(1.07)}}
.ring{position:absolute;left:50%;top:50%;width:var(--s);height:var(--s);margin:calc(var(--s) / -2) 0 0 calc(var(--s) / -2);transform:var(--t);transform-style:preserve-3d;}
.spin{position:relative;width:100%;height:100%;border-radius:50%;border:1px solid rgba(255,255,255,.22);animation:spin var(--d) linear infinite var(--dir,normal);}
.bead{position:absolute;left:50%;top:50%;width:13px;height:13px;margin:-6px 0 0 -6px;border-radius:50%;transform:rotate(var(--a)) translateX(var(--r));
 background:radial-gradient(circle at 30% 28%,#fff,rgba(255,255,255,.55) 30%,var(--c2) 85%);box-shadow:0 0 12px var(--c1);}
.stage.scan .spin{animation-duration:3.5s;}
.stage.scan .orb{animation:morph 2s ease-in-out infinite,throb .7s ease-in-out infinite alternate;}
div[data-testid="stVerticalBlockBorderWrapper"]{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14)!important;border-radius:18px;}
.stTextInput input,.stTextArea textarea,.stNumberInput input{background:rgba(255,255,255,.06)!important;color:#fff!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:10px!important;}
.stTextInput input:focus,.stTextArea textarea:focus,.stNumberInput input:focus{border-color:#38bdf8!important;box-shadow:0 0 0 2px rgba(56,189,248,.35)!important;}
.stButton>button{border-radius:10px;border:1px solid rgba(255,255,255,.28);background:transparent;color:#fff;font-weight:700;transition:transform .15s,box-shadow .15s;}
.stButton>button:hover{transform:translateY(-2px);border-color:#38bdf8;color:#fff;}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#4f46e5,#0ea5e9);border:0;padding:.65rem 1rem;font-size:1.05rem;}
.stButton>button[kind="primary"]:hover{box-shadow:0 8px 30px rgba(14,165,233,.5);}
.result{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.14);border-radius:18px;padding:24px 26px;}
.verdict{font:700 2rem 'Space Grotesk',sans-serif;color:var(--vc);text-shadow:0 0 28px var(--vc);animation:pop .55s cubic-bezier(.2,1.5,.4,1) both;}
@keyframes pop{from{opacity:0;transform:scale(1.3)}to{opacity:1;transform:scale(1)}}
.result h3{font:700 1.05rem 'Space Grotesk',sans-serif;color:#fff;margin:10px 0 4px;}
.result p{margin:0 0 16px;color:#a8b7d1;}
.meter{position:relative;height:10px;border-radius:99px;background:linear-gradient(90deg,#14b8a6,#eab308,#e11d48);margin:10px 0 6px;}
.dot{position:absolute;top:50%;left:var(--w);width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 0 18px #fff;transform:translate(-50%,-50%);animation:slide 1.3s cubic-bezier(.2,1,.3,1) .4s both;}
@keyframes slide{from{left:0%}to{left:var(--w)}}
.scale{display:flex;justify-content:space-between;font-size:.8rem;color:#7d8eab;}
.chip{display:inline-block;border:1px solid var(--vc);color:var(--vc);border-radius:99px;padding:4px 13px;margin:6px 7px 0 0;font-size:.86rem;}
.note{font-size:.78rem;color:#7d8eab;margin-top:16px;}
@media (max-width:640px){.headline{font-size:1.7rem;max-width:210px}.blurb{display:none}}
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
    "idle": ("#bae6fd", "#4f46e5", "#1e1b4b", "rgba(79,70,229,.55)"),
    "high": ("#fecdd3", "#e11d48", "#4c0519", "rgba(225,29,72,.55)"),
    "review": ("#fde68a", "#d97706", "#451a03", "rgba(217,119,6,.55)"),
    "low": ("#99f6e4", "#0d9488", "#042f2e", "rgba(13,148,136,.55)"),
}
LEVELS = {
    "high": ("High risk", "#fb7185",
             "Several strong scam signs were found.",
             "Do not share personal details or pay any fee. Verify the company independently."),
    "review": ("Needs a closer look", "#fbbf24",
               "Some warning signs were found.",
               "Check the company website and the recruiter before going further."),
    "low": ("No strong warning signs", "#5eead4",
            "Nothing in this posting stood out as a scam pattern.",
            "Still confirm the company and recruiter before sharing personal details."),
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
    <div class="ring" style="--s:340px;--t:rotateX(74deg) rotateZ(-20deg);--d:22s"><div class="spin">{beads(n1, 170)}</div></div>
    <div class="ring" style="--s:270px;--t:rotateX(74deg) rotateZ(24deg);--d:30s;--dir:reverse"><div class="spin">{beads(n2, 135)}</div></div>
    <h1 class="headline">Spot fake jobs before they spot you.</h1>
    <p class="blurb">Paste a posting. The model and a set of scam checks read it, and every warning sign starts to orbit.</p>
    </div>""")


def card(title, text, color="#fbbf24"):
    return flat(f"""<div class="result" style="--vc:{color}"><div class="verdict" style="font-size:1.4rem">{title}</div>
    <p style="margin-top:8px">{text}</p></div>""")


# ---------------------------------------------------------------- checks
def is_junk(text: str) -> bool:
    t = text.strip()
    words = re.findall(r"[A-Za-z]+", t)
    if len(t) < 40 or len(words) < 8:
        return True
    if len({w.lower() for w in words}) / len(words) < 0.4:
        return True
    if sum(c.isalpha() for c in t) / len(t) < 0.5:
        return True
    if re.search(r"(.)\1{5,}", t):
        return True
    with_vowel = sum(bool(re.search(r"[aeiouy]", w.lower())) for w in words)
    return with_vowel / len(words) < 0.7


def monthly_usd(amount, currency, period):
    return amount * RATE_TO_USD[currency] * PERIOD_TO_MONTH[period]


def check_salary(cur, lo, hi, per):
    """Returns (error, provided, monthly_usd_of_top)."""
    if lo == 0 and hi == 0:
        return None, False, 0
    if lo < 0 or hi < 0:
        return "Salary cannot be negative.", False, 0
    if lo == 0 or hi == 0:
        return "Enter both a minimum and a maximum, or leave both at 0 to skip the salary.", False, 0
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
SYMBOL_CUR = {"$": "USD", "usd": "USD", "pkr": "PKR", "rs": "PKR", "rs.": "PKR", "£": "GBP", "€": "EUR"}
MULT = {"k": 1e3, "m": 1e6, "lakh": 1e5, "lac": 1e5}


def period_of(word):
    w = word.lower()
    for key, name in (("hour", "Hour"), ("hr", "Hour"), ("day", "Day"), ("daily", "Day"),
                      ("week", "Week"), ("month", "Month"), ("year", "Year"), ("annum", "Year")):
        if w.startswith(key):
            return name
    return "Month"


def pay_in_text(text):
    top = 0.0
    for m in PAY_RE.finditer(text):
        cur = SYMBOL_CUR.get(m.group(1).lower())
        if not cur:
            continue
        amount = float(m.group(2).replace(",", "")) * MULT.get((m.group(3) or "").lower(), 1)
        top = max(top, monthly_usd(amount, cur, period_of(m.group(4))))
    return top


# ---------------------------------------------------------------- layout
stage_slot = st.empty()
stage_slot.markdown(stage(), unsafe_allow_html=True)

DEFAULTS = dict(title="", profile="", desc="", req="", ben="", cur="USD", per="Month",
                smin=0.0, smax=0.0, remote=False, logo=False, quest=False)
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
        profile=("Northwind Logistics is a regional freight company with 400 employees "
                 "and offices in three cities."),
        desc=("We are hiring an Accounts Payable Specialist to process vendor invoices, "
              "reconcile monthly statements and support the quarterly close. You will "
              "work with the finance team and report to the Controller."),
        req="Bachelor's degree in accounting or finance. 2 years of AP experience. Excel proficiency.",
        ben="Health insurance, paid leave, annual bonus.",
        cur="USD", per="Year", smin=52000.0, smax=60000.0,
        remote=False, logo=True, quest=True)


left, right = st.columns([1.15, 0.85], gap="large")

with left:
    b1, b2 = st.columns(2)
    b1.button("Load a scam example", on_click=load_scam, use_container_width=True)
    b2.button("Load a real example", on_click=load_real, use_container_width=True)
    with st.container(border=True):
        st.text_input("Job title", key="title")
        st.text_area("Job description", key="desc", height=170)
        st.text_area("Company profile (leave empty if none)", key="profile", height=90)
        st.text_area("Requirements (leave empty if none)", key="req", height=90)
        st.text_area("Benefits (leave empty if none)", key="ben", height=70)
        st.markdown("**Salary** (leave both numbers at 0 if not listed)")
        s1, s2 = st.columns(2)
        s1.selectbox("Currency", CURRENCIES, key="cur")
        s2.selectbox("Pay period", PERIODS, key="per")
        s3, s4 = st.columns(2)
        s3.number_input("Minimum", step=100.0, format="%.2f", key="smin")
        s4.number_input("Maximum", step=100.0, format="%.2f", key="smax")
        c1, c2, c3 = st.columns(3)
        c1.checkbox("Remote job", key="remote")
        c2.checkbox("Has company logo", key="logo")
        c3.checkbox("Has screening questions", key="quest")
        go = st.button("Check this posting", type="primary", use_container_width=True)

with right:
    result_slot = st.empty()
    result_slot.markdown(card("Your result appears here",
                              "Fill in the posting on the left and press Check this posting.",
                              "#7dd3fc"), unsafe_allow_html=True)

# ---------------------------------------------------------------- analysis
if go:
    s = st.session_state

    if is_junk(s.desc):
        result_slot.markdown(card(
            "Add a real description",
            "That text is too short or does not look like a job description. "
            "Write a few sentences about the role, the duties and the requirements.",
            "#fbbf24"), unsafe_allow_html=True)
        st.stop()

    err, has_salary, salary_month = check_salary(s.cur, s.smin, s.smax, s.per)
    if err:
        result_slot.markdown(card("Check the salary", err, "#fbbf24"), unsafe_allow_html=True)
        st.stop()

    stage_slot.markdown(stage("scan"), unsafe_allow_html=True)
    result_slot.markdown(card("Reading the posting",
                              "Running the model and the scam checks...", "#7dd3fc"),
                         unsafe_allow_html=True)
    time.sleep(1.8)

    text = " ".join([s.title, s.profile, s.desc, s.req, s.ben])
    low = text.lower()
    row = pd.DataFrame([{
        "text": text,
        "no_company_profile": int(s.profile.strip() == ""),
        "no_salary": int(not has_salary),
        "no_requirements": int(s.req.strip() == ""),
        "desc_length": len(s.desc),
        "telecommuting": int(s.remote),
        "has_company_logo": int(s.logo),
        "has_questions": int(s.quest),
    }])
    score = float(model.decision_function(row)[0])

    strong, weak = [], []
    if FEE_RE.search(low):
        strong.append("Asks for a fee or payment before the job starts")
    if BANK_RE.search(low):
        strong.append("Asks for bank, card or ID details")
    if has_salary and salary_month > LIMIT_USD_MONTH:
        strong.append(f"Salary is unrealistic: the top of the range is about USD {salary_month:,.0f} "
                      f"a month, above the USD {LIMIT_USD_MONTH:,} limit")
    text_pay = pay_in_text(low)
    if text_pay > LIMIT_USD_MONTH:
        strong.append(f"Pay written in the description is unrealistic: about USD {text_pay:,.0f} a month")

    if not s.profile.strip():
        weak.append("No company profile")
    if not has_salary:
        weak.append("No salary listed")
    if not s.req.strip():
        weak.append("No requirements listed")
    if len(s.desc) < 300:
        weak.append("Short description")
    if re.search(r"urgent|immediately|asap|hiring now|start today|limited positions", low):
        weak.append("Urgency language")
    if re.search(r"earn|commission|unlimited|weekly pay|no experience", low):
        weak.append("Big money promises")
    if re.search(r"@|whatsapp|telegram|\+?\d[\d\s\-]{8,}\d", low):
        weak.append("Contact through email, phone or chat app")

    model_flag = ["The model found wording similar to known fake postings"] if score > 0 else []

    if strong or score > 0.5 or (score > 0 and len(weak) >= 4):
        level = "high"
    elif score > 0 or len(weak) >= 3:
        level = "review"
    else:
        level = "low"

    reasons = strong + model_flag + (weak if level != "low" else [])
    pct = round(100 / (1 + math.exp(-2.5 * score)))
    pct = max(pct, 85) if level == "high" else min(max(pct, 40), 70) if level == "review" else min(pct, 35)

    word, color, head, sub = LEVELS[level]
    chips = "".join(f'<span class="chip">{r}</span>' for r in reasons) or \
        '<span class="chip">No specific warnings</span>'

    stage_slot.markdown(stage(level, max(3, len(reasons))), unsafe_allow_html=True)
    result_slot.markdown(flat(f"""
    <div class="result" style="--vc:{color}">
    <div class="verdict">{word}</div>
    <h3>{head}</h3><p>{sub}</p>
    <div class="meter"><div class="dot" style="--w:{pct}%"></div></div>
    <div class="scale"><span>Low risk</span><span>High risk</span></div>
    <div style="margin-top:14px">{chips}</div>
    <div class="note">The marker combines the model score and the checks. It is not a probability.
    Salary limits use approximate fixed exchange rates. This is an educational tool, not a guarantee.</div>
    </div>"""), unsafe_allow_html=True)
