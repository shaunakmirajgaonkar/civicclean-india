import hashlib
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "civicclean.db"
DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="CivicClean India",
    page_icon="🚻",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PROFESSIONAL UI
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root{
 --ink:#172033; --muted:#64748b; --line:#e5eaf1; --blue:#2563eb;
 --blue2:#eff6ff; --green:#16a34a; --green2:#ecfdf3;
 --amber:#d97706; --amber2:#fffbeb; --red:#dc2626; --red2:#fef2f2;
}
html, body, [class*="css"] { font-family:Inter, sans-serif; }
.stApp { background:#f7f9fc; color:var(--ink); }
.block-container { max-width:1520px; padding:22px 30px 55px; }
[data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:var(--ink); }
[data-testid="stSidebar"] .stRadio label { font-size:13px; }

.brand { font-size:27px; font-weight:800; letter-spacing:-.9px; }
.brand span { color:var(--blue); }
.tagline { color:var(--muted); font-size:11px; line-height:1.5; margin-top:2px; }

.page-header {
  background:#fff; border:1px solid var(--line); border-radius:18px;
  padding:20px 22px; margin-bottom:18px; box-shadow:0 3px 14px rgba(15,23,42,.035);
  display:flex; align-items:center; justify-content:space-between; gap:18px;
}
.page-title {
  margin:0 !important; padding:0 !important; font-size:28px !important;
  line-height:1.2 !important; font-weight:800 !important; letter-spacing:-.8px !important;
  color:var(--ink) !important; overflow:visible !important;
}
.page-subtitle { margin-top:5px; color:var(--muted); font-size:13px; line-height:1.5; }
.local-pill {
 background:var(--green2); color:#15803d; border:1px solid #bbf7d0;
 padding:7px 11px; border-radius:999px; font-size:11px; font-weight:700; white-space:nowrap;
}
.kpi {
 background:#fff; border:1px solid var(--line); border-radius:16px; padding:17px 18px;
 min-height:108px; box-shadow:0 3px 12px rgba(15,23,42,.035);
}
.kpi-label { color:var(--muted); font-size:10px; font-weight:800; text-transform:uppercase; letter-spacing:.55px; }
.kpi-value { color:var(--ink); font-size:28px; font-weight:800; margin-top:6px; letter-spacing:-.7px; }
.kpi-note { color:var(--muted); font-size:11px; margin-top:5px; }
.section-title { font-size:18px; font-weight:800; margin:22px 0 10px; color:var(--ink); }
.card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px; box-shadow:0 3px 12px rgba(15,23,42,.035); }
.badge { display:inline-block; padding:4px 9px; border-radius:999px; font-size:10px; font-weight:800; }
.good { background:var(--green2); color:#15803d; border:1px solid #bbf7d0; }
.warn { background:var(--amber2); color:#a16207; border:1px solid #fde68a; }
.risk { background:var(--red2); color:#b91c1c; border:1px solid #fecaca; }
.info { background:var(--blue2); color:#1d4ed8; border:1px solid #bfdbfe; }
.muted { color:var(--muted); font-size:12px; }
.notice { background:#f8fafc; border:1px solid var(--line); border-radius:12px; padding:12px 14px; color:#475569; font-size:12px; line-height:1.6; }
.govbox { background:linear-gradient(135deg,#eff6ff,#f8fbff); border:1px solid #bfdbfe; border-radius:14px; padding:14px 16px; }
.feature { background:#fff; border:1px solid var(--line); border-radius:13px; padding:12px; }
.feature-label { color:var(--muted); font-size:9px; font-weight:800; text-transform:uppercase; letter-spacing:.45px; }
.feature-value { font-size:18px; font-weight:800; margin-top:3px; }
.score-large { font-size:46px; font-weight:800; line-height:1.05; letter-spacing:-1.7px; }
div[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-radius:14px; padding:11px; }
.stButton > button { border-radius:10px; font-weight:700; min-height:42px; }
.stTextInput input, .stSelectbox div, .stTextArea textarea { border-radius:10px !important; }
hr { border-color:var(--line); }
footer { visibility:hidden; }
@media (max-width: 800px) {
 .block-container { padding:14px 14px 40px; }
 .page-header { align-items:flex-start; }
 .page-title { font-size:24px !important; }
 .local-pill { display:none; }
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE
# ============================================================
def get_db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    c = get_db()
    cur = c.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS toilets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, city TEXT NOT NULL, state TEXT NOT NULL,
        ward TEXT, address TEXT, lat REAL, lon REAL,
        accessibility INTEGER DEFAULT 0, women INTEGER DEFAULT 1, men INTEGER DEFAULT 1,
        water INTEGER DEFAULT 0, lighting INTEGER DEFAULT 0, soap INTEGER DEFAULT 0,
        hours TEXT, owner TEXT, cleanliness REAL DEFAULT 50, safety REAL DEFAULT 50,
        usability REAL DEFAULT 50, overall REAL DEFAULT 60, status TEXT,
        verification_status TEXT DEFAULT 'Pending',
        verified_by TEXT, verified_at TEXT, verification_expiry TEXT,
        last_cleaned TEXT, reports INTEGER DEFAULT 0, created_at TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT, toilet_id INTEGER,
        category TEXT, severity TEXT, description TEXT, created_at TEXT,
        resolved INTEGER DEFAULT 0, resolved_at TEXT, resolved_by TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS cleanings(
        id INTEGER PRIMARY KEY AUTOINCREMENT, toilet_id INTEGER,
        cleaned_at TEXT, team TEXT, condition TEXT, notes TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS inspections(
        id INTEGER PRIMARY KEY AUTOINCREMENT, toilet_id INTEGER, filename TEXT,
        sha256 TEXT, score REAL, quality REAL, risk_signal REAL,
        brightness REAL, contrast REAL, sharpness REAL, entropy REAL,
        dark_pct REAL, bright_pct REAL, stain_pct REAL, edge_pct REAL,
        analyzed_at TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS verification_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, toilet_id INTEGER,
        action TEXT, officer TEXT, remarks TEXT, timestamp TEXT
    )""")
    c.commit()
    c.close()

def score_status(score, verification_status):
    if verification_status == "Pending": return "Pending Verification"
    if verification_status == "Rejected": return "Rejected"
    if verification_status == "Expired": return "Expired"
    if score >= 85: return "Excellent"
    if score >= 70: return "Good"
    if score >= 50: return "Needs Attention"
    return "Critical"

# Score is always 20–100. The weighted operational score is 0–100,
# then mapped to a guaranteed 20–100 public-facing score.
def calculate_score(cleanliness, safety, usability, water, lighting, accessibility, soap, maintenance):
    weighted = (
        cleanliness * .22 +
        safety * .18 +
        usability * .15 +
        water * .10 +
        lighting * .08 +
        accessibility * .10 +
        soap * .07 +
        maintenance * .10
    )
    return round(20 + 0.80 * float(np.clip(weighted, 0, 100)), 1)

def seed_demo():
    c = get_db()
    cur = c.cursor()
    cur.execute("SELECT COUNT(*) FROM toilets")
    if cur.fetchone()[0]:
        c.close()
        return

    cities = [
        ("New Delhi","Delhi",28.6139,77.2090),("Mumbai","Maharashtra",19.0760,72.8777),
        ("Pune","Maharashtra",18.5204,73.8567),("Bengaluru","Karnataka",12.9716,77.5946),
        ("Hyderabad","Telangana",17.3850,78.4867),("Chennai","Tamil Nadu",13.0827,80.2707),
        ("Kolkata","West Bengal",22.5726,88.3639),("Ahmedabad","Gujarat",23.0225,72.5714),
        ("Lucknow","Uttar Pradesh",26.8467,80.9462),("Jaipur","Rajasthan",26.9124,75.7873),
        ("Kochi","Kerala",9.9312,76.2673),("Chandigarh","Chandigarh",30.7333,76.7794),
        ("Bhubaneswar","Odisha",20.2961,85.8245),("Gurugram","Haryana",28.4595,77.0266),
        ("Indore","Madhya Pradesh",22.7196,75.8577),("Surat","Gujarat",21.1702,72.8311),
        ("Nagpur","Maharashtra",21.1458,79.0882),("Patna","Bihar",25.5941,85.1376),
        ("Bhopal","Madhya Pradesh",23.2599,77.4126),("Visakhapatnam","Andhra Pradesh",17.6868,83.2185)
    ]
    wards = ["Central","North","South","East","West"]
    labels = ["Community Toilet","Transit Toilet","Market Toilet","Park Toilet","Municipal Public Toilet","Smart Public Toilet"]
    now = datetime.now()
    rows = []
    for i,(city,state,lat,lon) in enumerate(cities):
        for j in range(2 if i < 10 else 1):
            clean = 45 + ((i*11+j*17)%51)
            safety = 50 + ((i*7+j*13)%46)
            usability = 48 + ((i*9+j*15)%48)
            water = 45 + ((i*5+j*19)%51)
            lighting = 48 + ((i*3+j*23)%48)
            access = 35 + ((i*13+j*17)%66)
            soap = 40 + ((i*17+j*11)%61)
            maintenance = 45 + ((i*19+j*7)%51)
            score = calculate_score(clean,safety,usability,water,lighting,access,soap,maintenance)
            verification = ["Pending","Verified","Verified","Verified"][i%4]
            rows.append((
                f"{labels[(i+j)%len(labels)]} {j+1}", city, state, wards[(i+j)%len(wards)],
                f"{labels[(i+j)%len(labels)]}, {city}, {state}",
                lat+(j-.5)*.014, lon+(j-.5)*.014, int(access>=60), 1, 1,
                int(water>=65), int(lighting>=65), int(soap>=65), "06:00–22:00",
                "Municipal / ULB", clean,safety,usability,score,score_status(score,verification),
                verification, "Demo Officer" if verification=="Verified" else None,
                (now-timedelta(days=(i+j)%12)).isoformat(timespec="minutes") if verification=="Verified" else None,
                (now+timedelta(days=180)).strftime("%Y-%m-%d") if verification=="Verified" else None,
                (now-timedelta(days=(i+j)%8)).strftime("%Y-%m-%d"), (i+j)%5,
                now.isoformat(timespec="minutes")
            ))
    cur.executemany("""INSERT INTO toilets(
        name,city,state,ward,address,lat,lon,accessibility,women,men,water,lighting,soap,hours,owner,
        cleanliness,safety,usability,overall,status,verification_status,verified_by,verified_at,
        verification_expiry,last_cleaned,reports,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", rows)
    c.commit()
    c.close()

def reconcile_verification_expiry():
    c = get_db()
    cur = c.cursor()
    cur.execute("""UPDATE toilets
                   SET verification_status='Expired', status='Expired'
                   WHERE verification_status='Verified'
                     AND verification_expiry IS NOT NULL
                     AND date(verification_expiry) < date('now')""")
    c.commit()
    c.close()

init_db()
reconcile_verification_expiry()
seed_demo()

@st.cache_data(ttl=5)
def load_toilets():
    c = get_db()
    df = pd.read_sql_query("SELECT * FROM toilets ORDER BY overall DESC", c)
    c.close()
    return df

def refresh():
    st.cache_data.clear()

# ============================================================
# ROBUST LOCAL IMAGE ANALYSIS
# ============================================================
def safe_laplacian(gray):
    arr = np.asarray(gray)
    if arr.size == 0:
        return 0.0
    if arr.ndim != 2:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    if min(arr.shape) < 3:
        return float(np.var(arr.astype(np.float32)))
    return float(cv2.Laplacian(arr, cv2.CV_64F).var())

def safe_edges(gray):
    arr = np.asarray(gray)
    if arr.size == 0 or min(arr.shape) < 3:
        return 0.0
    return float((cv2.Canny(arr,50,150)>0).mean()*100)

def entropy(gray):
    arr = np.asarray(gray)
    if arr.size == 0: return 0.0
    h = np.histogram(arr,bins=256,range=(0,256),density=True)[0]
    h = h[h>0]
    return float(-(h*np.log2(h)).sum())

def _piecewise_score(x, points):
    xs, ys = zip(*points)
    return float(np.interp(float(x), xs, ys))

def analyze_image(uploaded):
    """Analyze inspection evidence with calibrated visibility-aware scoring.

    Important design rule: image evidence quality is NOT the same thing as
    toilet hygiene. A dark/blurred photo receives a low evidence score even
    if noise creates a high Laplacian value. This prevents the old 67.7/100
    result for the dark sample image.
    """
    raw = uploaded.getvalue()
    if not raw:
        raise ValueError("The uploaded file is empty.")

    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError("This is not a readable JPG, PNG or WEBP image.") from e

    if image.width < 32 or image.height < 32:
        raise ValueError("Image is too small. Please upload an image at least 32×32 pixels.")

    # Fixed analysis canvas. Every operation uses this same valid array.
    rgb = np.asarray(image)
    canvas = cv2.resize(rgb, (512, 512), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(canvas, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(canvas, cv2.COLOR_RGB2HSV)

    brightness = float(gray.mean())
    contrast = float(gray.std())
    raw_sharpness = safe_laplacian(gray)
    ent = entropy(gray)
    dark = float((gray < 45).mean() * 100)
    bright = float((gray > 245).mean() * 100)
    edge = safe_edges(gray)

    # Color-region signals are deliberately described as "stain-like" rather
    # than stains: tiles, wood, rust, fixtures and legitimate colors can match.
    H, S, V = cv2.split(hsv)
    warm = ((S > 55) & (V > 45) & ((H < 28) | (H > 170))).mean() * 100
    yellow = ((H >= 20) & (H <= 45) & (S > 45) & (V > 70)).mean() * 100
    stain = float(np.clip(warm * .65 + yellow * .35, 0, 100))

    # 4x4 regional consistency.
    tile_values = []
    for row in np.array_split(gray, 4, axis=0):
        for tile in np.array_split(row, 4, axis=1):
            if tile.size:
                tile_values.append([
                    float(tile.mean()),
                    float(tile.std()),
                    safe_laplacian(tile),
                    safe_edges(tile)
                ])
    tile_values = np.asarray(tile_values, dtype=np.float32)
    variation = float(np.mean(np.std(tile_values, axis=0))) if len(tile_values) else 0.0

    # ------------------------------------------------------------
    # CALIBRATED EVIDENCE FEATURES
    # ------------------------------------------------------------
    # Visibility is intentionally nonlinear: very dark and very bright photos
    # are poor inspection evidence even if other metrics look "interesting".
    visibility = _piecewise_score(brightness, [
        (0, 5), (40, 10), (60, 25), (80, 40), (110, 65),
        (140, 95), (180, 100), (210, 90), (230, 65), (245, 35), (255, 15)
    ])

    contrast_score = float(np.clip((contrast - 5) / 45 * 100, 0, 100))
    entropy_score = float(np.clip((ent - 2.5) / 5.5 * 100, 0, 100))

    # Sharpness is only trusted when contrast/visibility are adequate. This
    # prevents sensor noise in dark photos from falsely boosting the score.
    sharp_raw = float(np.clip(raw_sharpness / 7 * 100, 0, 100))
    sharp_trust = min(1.0, visibility / 70.0, contrast_score / 55.0)
    sharp_score = float(sharp_raw * max(0.0, min(1.0, sharp_trust)))

    dark_penalty = float(np.clip(dark * 1.7, 0, 100))
    bright_penalty = float(np.clip(bright * 2.5, 0, 100))
    edge_penalty = float(np.clip(max(0, edge - 2.0) * 2.0, 0, 100))
    stain_penalty = float(np.clip(stain * 3.0, 0, 100))
    variation_penalty = float(np.clip(variation * 1.5, 0, 100))

    # Evidence score: not a hygiene certification.
    evidence = (
        visibility * .30 +
        contrast_score * .14 +
        sharp_score * .08 +
        entropy_score * .08 +
        (100 - dark_penalty) * .10 +
        (100 - bright_penalty) * .07 +
        (100 - edge_penalty) * .06 +
        (100 - stain_penalty) * .09 +
        (100 - variation_penalty) * .08
    )

    # Hard evidence-quality gates.
    if brightness < 45:
        evidence = min(evidence, 25.0)
    elif brightness < 65:
        evidence = min(evidence, 35.0)
    elif brightness < 85:
        evidence = min(evidence, 48.0)
    elif brightness > 245:
        evidence = min(evidence, 38.0)

    if contrast < 8:
        evidence = min(evidence, 40.0)
    elif contrast < 14:
        evidence = min(evidence, 52.0)

    evidence = float(np.clip(evidence, 20, 100))

    # Image risk combines poor visibility and visual warning signals.
    visibility_risk = 100 - visibility
    risk = (
        visibility_risk * .45 +
        dark_penalty * .15 +
        bright_penalty * .08 +
        edge_penalty * .08 +
        stain_penalty * .16 +
        variation_penalty * .08
    )
    risk = float(np.clip(risk, 0, 100))

    quality = float(np.clip(
        visibility * .45 + contrast_score * .25 + sharp_score * .15 + entropy_score * .15,
        0, 100
    ))

    # Human-readable inspection recommendation.
    if evidence < 40:
        recommendation = "RETAKE PHOTO"
        recommendation_detail = "Image visibility is insufficient for dependable visual inspection."
    elif evidence < 60:
        recommendation = "LIMITED EVIDENCE"
        recommendation_detail = "Photo can support a preliminary review but should not be treated as strong evidence."
    elif evidence < 80:
        recommendation = "USABLE EVIDENCE"
        recommendation_detail = "Photo is usable for preliminary visual review; field verification remains important."
    else:
        recommendation = "STRONG EVIDENCE"
        recommendation_detail = "Photo has good visual quality for preliminary inspection review."

    sha = hashlib.sha256(raw).hexdigest()
    return {
        "image": image,
        "score": round(evidence, 1),
        "quality": round(quality, 1),
        "risk": round(risk, 1),
        "brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "sharpness": round(raw_sharpness, 1),
        "entropy": round(ent, 2),
        "dark": round(dark, 2),
        "bright": round(bright, 2),
        "stain": round(stain, 2),
        "edge": round(edge, 2),
        "variation": round(variation, 2),
        "recommendation": recommendation,
        "recommendation_detail": recommendation_detail,
        "sha": sha
    }

# ============================================================
# UI HELPERS
# ============================================================
def page_header(title, subtitle):
    st.markdown(f"""<div class="page-header">
      <div><div class="page-title">{title}</div><div class="page-subtitle">{subtitle}</div></div>
      <span class="local-pill">● Local Mode &nbsp;|&nbsp; No external APIs</span>
    </div>""", unsafe_allow_html=True)

def badge(value):
    cls = {
        "Excellent":"good","Good":"good","Needs Attention":"warn","Critical":"risk",
        "Pending Verification":"info","Verified":"good","Rejected":"risk","Expired":"risk"
    }.get(value,"info")
    return f'<span class="badge {cls}">{value}</span>'

def update_facility_score(tid, values, verified_status=None):
    c=get_db(); cur=c.cursor()
    row=cur.execute("SELECT * FROM toilets WHERE id=?",(tid,)).fetchone()
    cols=[d[0] for d in cur.description]
    if not row: c.close(); return
    record=dict(zip(cols,row))
    score=calculate_score(
        values["cleanliness"],values["safety"],values["usability"],values["water"],
        values["lighting"],values["accessibility"],values["soap"],values["maintenance"]
    )
    vs=verified_status or record["verification_status"]
    cur.execute("""UPDATE toilets SET cleanliness=?,safety=?,usability=?,water=?,lighting=?,soap=?,
        accessibility=?,overall=?,status=?,verification_status=? WHERE id=?""",
        (values["cleanliness"],values["safety"],values["usability"],int(values["water"]>=60),
         int(values["lighting"]>=60),int(values["soap"]>=60),int(values["accessibility"]>=60),
         score,score_status(score,vs),vs,tid))
    c.commit(); c.close(); refresh()

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown('<div class="brand">Civic<span>Clean</span></div>',unsafe_allow_html=True)
    st.markdown('<div class="tagline">India Public Toilet Safety & Cleanliness Mapper<br>Government-ready local civic sanitation platform</div>',unsafe_allow_html=True)
    st.divider()
    role=st.selectbox("Operating role",["Public User","Field Inspector","ULB / Government Admin"])
    nav=[
        "Executive Dashboard","Toilet Explorer","India Map","Verification Center",
        "Image Inspection","Citizen Reports","Cleaning Operations","Analytics","Registry"
    ]
    if role=="Public User":
        nav=["Public Dashboard","Toilet Explorer","India Map","Citizen Reports"]
    page=st.radio("Navigation",nav,label_visibility="collapsed")
    st.divider()
    st.markdown("**System status**")
    st.markdown('<span class="badge good">● ALL SYSTEMS LOCAL</span>',unsafe_allow_html=True)
    st.caption("SQLite · OpenCV · Plotly · Streamlit")
    df=load_toilets()
    c=get_db()
    inspections=int(c.execute("SELECT COUNT(*) FROM inspections").fetchone()[0])
    open_reports=int(c.execute("SELECT COUNT(*) FROM reports WHERE resolved=0").fetchone()[0])
    pending=int(c.execute("SELECT COUNT(*) FROM toilets WHERE verification_status='Pending'").fetchone()[0])
    c.close()
    st.divider()
    st.markdown("**Live data snapshot**")
    st.metric("Registered toilets",len(df))
    st.metric("Pending verification",pending)
    st.metric("Open reports",open_reports)

# ============================================================
# PUBLIC DASHBOARD
# ============================================================
if page=="Public Dashboard":
    df=load_toilets()
    page_header("Find Safe Public Toilets","Public-facing view for citizens to discover usable sanitation facilities")
    a,b,c,d=st.columns(4)
    verified=df[df.verification_status=="Verified"]
    a.metric("Verified facilities",len(verified))
    b.metric("Good / Excellent",int((verified.overall>=70).sum()))
    c.metric("Needs attention",int((verified.overall<70).sum()))
    d.metric("Cities covered",df.city.nunique())
    st.markdown('<div class="section-title">Recommended facilities</div>',unsafe_allow_html=True)
    rec=verified.sort_values("overall",ascending=False).head(10)
    for _,r in rec.iterrows():
        st.markdown(f"""<div class="card" style="margin-bottom:8px">
        <b>{r['name']}</b> · {r['city']}<br>
        {badge(r['status'])} <span class="muted">Score {r['overall']}/100 · {r['hours']}</span><br>
        <span class="muted">{r['address']}</span>
        </div>""",unsafe_allow_html=True)

# ============================================================
# EXECUTIVE DASHBOARD
# ============================================================
elif page=="Executive Dashboard":
    df=load_toilets()
    verified=df[df.verification_status=="Verified"]
    avg=round(verified.overall.mean(),1) if len(verified) else 0
    excellent=int((verified.overall>=85).sum()); good=int(((verified.overall>=70)&(verified.overall<85)).sum())
    attention=int(((verified.overall>=50)&(verified.overall<70)).sum()); critical=int((verified.overall<50).sum())
    pending=int((df.verification_status=="Pending").sum())
    c=get_db()
    open_reports=int(c.execute("SELECT COUNT(*) FROM reports WHERE resolved=0").fetchone()[0])
    overdue=int(c.execute("""SELECT COUNT(*) FROM toilets
        WHERE verification_status='Verified' AND verification_expiry IS NOT NULL
        AND date(verification_expiry)<date('now')""").fetchone()[0])
    c.close()

    page_header("Executive Dashboard","National operational command center for public toilet safety, cleanliness and verification")
    cards=[
        ("Verified Toilets",len(verified),"Facilities with completed verification"),
        ("Average Score",f"{avg}/100","Verified facilities only"),
        ("Needs Attention",attention,"Score 50–69"),
        ("Pending Verification",pending,"Awaiting field validation"),
        ("Open Reports",open_reports,"Citizen issues requiring action"),
        ("Expired Verification",overdue,"Re-verification required"),
    ]
    cols=st.columns(6)
    for col,(label,value,note) in zip(cols,cards):
        col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)

    st.markdown('<div class="section-title">Government operational overview</div>',unsafe_allow_html=True)
    st.markdown("""<div class="govbox"><b>Recommended operating model:</b>
    Field inspectors verify facilities, ULB administrators review evidence and close issues,
    while citizens provide reports. Every verification action is timestamped in a local audit log.</div>""",unsafe_allow_html=True)

    a,b=st.columns([1.4,1])
    with a:
        if len(df):
            fig=px.scatter_mapbox(df,lat="lat",lon="lon",color="status",size="overall",
                hover_name="name",hover_data=["city","state","overall","verification_status"],
                zoom=3.3,height=420,
                color_discrete_map={"Excellent":"#16a34a","Good":"#22c55e","Needs Attention":"#f59e0b",
                                    "Critical":"#dc2626","Pending Verification":"#2563eb","Rejected":"#7f1d1d","Expired":"#991b1b"})
            fig.update_layout(mapbox_style="open-street-map",margin=dict(l=0,r=0,t=0,b=0))
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    with b:
        counts=df.status.value_counts().reset_index(); counts.columns=["Status","Locations"]
        fig=px.pie(counts,names="Status",values="Locations",hole=.62,height=420)
        fig.update_layout(margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})

    st.markdown('<div class="section-title">Score methodology</div>',unsafe_allow_html=True)
    factors=pd.DataFrame({
        "Factor":["Cleanliness","Safety","Usability","Water","Accessibility","Maintenance","Lighting","Soap / supplies"],
        "Weight":["22%","18%","15%","10%","10%","10%","8%","7%"]
    })
    st.dataframe(factors,use_container_width=True,hide_index=True)
    st.caption("Public-facing facility score is constrained to 20–100. It is a decision-support score, not a legal or certified hygiene rating.")

# ============================================================
# TOILET EXPLORER
# ============================================================
elif page=="Toilet Explorer":
    page_header("Toilet Explorer","Search and compare facilities using the operational score and verification status")
    df=load_toilets()
    q=st.text_input("Search",placeholder="Facility, city, state, ward or address")
    a,b,c,d=st.columns(4)
    with a: states=st.multiselect("State / UT",sorted(df.state.unique()))
    with b: cities=st.multiselect("City",sorted(df.city.unique()))
    with c: statuses=st.multiselect("Score status",sorted(df.status.unique()))
    with d: minscore=st.slider("Minimum score",20,100,20)
    f=df[df.overall>=minscore]
    if q: f=f[f.apply(lambda r:q.lower() in " ".join(map(str,r.values)).lower(),axis=1)]
    if states: f=f[f.state.isin(states)]
    if cities: f=f[f.city.isin(cities)]
    if statuses: f=f[f.status.isin(statuses)]
    st.caption(f"{len(f)} facilities match your filters.")
    out=f[["name","city","state","ward","overall","status","verification_status","last_cleaned","reports"]].copy()
    out.columns=["Toilet","City","State","Ward","Score","Score Status","Verification","Last cleaned","Reports"]
    st.dataframe(out,use_container_width=True,hide_index=True)

# ============================================================
# INDIA MAP
# ============================================================
elif page=="India Map":
    page_header("India Map","Facility-level geospatial monitoring for citizens, inspectors and ULB teams")
    df=load_toilets()
    a,b,c=st.columns(3)
    with a: states=st.multiselect("State / UT",sorted(df.state.unique()))
    with b: cities=st.multiselect("City",sorted(df.city.unique()))
    with c: statuses=st.multiselect("Status",sorted(df.status.unique()),default=sorted(df.status.unique()))
    f=df[df.status.isin(statuses)]
    if states: f=f[f.state.isin(states)]
    if cities: f=f[f.city.isin(cities)]
    fig=px.scatter_mapbox(f,lat="lat",lon="lon",color="status",size="overall",hover_name="name",
        hover_data=["city","state","ward","overall","verification_status"],zoom=3.4,height=660)
    fig.update_layout(mapbox_style="open-street-map",margin=dict(l=0,r=0,t=0,b=0))
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})

# ============================================================
# VERIFICATION CENTER
# ============================================================
elif page=="Verification Center":
    page_header("Verification Center","Structured field verification, evidence capture and audit-ready approvals")
    if role=="Public User":
        st.warning("Verification actions are available to Field Inspector and ULB / Government Admin roles.")
    else:
        df=load_toilets()
        a,b,c=st.columns(3)
        with a: queue=st.selectbox("Queue",["Pending","Verified","Expired","Rejected"])
        with b: city_filter=st.multiselect("City",sorted(df.city.unique()))
        with c: state_filter=st.multiselect("State / UT",sorted(df.state.unique()))
        q=df[df.verification_status==queue].copy()
        if city_filter: q=q[q.city.isin(city_filter)]
        if state_filter: q=q[q.state.isin(state_filter)]
        st.caption(f"{len(q)} facilities in this verification queue.")
        if len(q):
            st.dataframe(q[["id","name","city","state","ward","overall","verification_status","verified_by","verification_expiry"]],
                         use_container_width=True,hide_index=True)
            choices={f"{r.id} · {r.name} · {r.city}":int(r.id) for _,r in q.iterrows()}
            selected=st.selectbox("Select facility",list(choices.keys()))
            tid=choices[selected]
            row=df[df.id==tid].iloc[0]
            st.markdown(f"""<div class="card"><b>{row['name']}</b> · {row['city']}, {row['state']}<br>
            Current score: <b>{row['overall']}/100</b> · {badge(row['verification_status'])}<br>
            <span class="muted">{row['address']}</span></div>""",unsafe_allow_html=True)

            st.markdown('<div class="section-title">Field verification checklist</div>',unsafe_allow_html=True)
            with st.form("verify_form"):
                c1,c2,c3,c4=st.columns(4)
                with c1:
                    clean=st.slider("Cleanliness",0,100,int(row.cleanliness))
                    safety=st.slider("Safety",0,100,int(row.safety))
                with c2:
                    usability=st.slider("Usability",0,100,int(row.usability))
                    water=st.slider("Water availability",0,100,80 if row.water else 40)
                with c3:
                    lighting=st.slider("Lighting",0,100,80 if row.lighting else 40)
                    accessibility=st.slider("Accessibility",0,100,80 if row.accessibility else 35)
                with c4:
                    soap=st.slider("Soap / supplies",0,100,80 if row.soap else 40)
                    maintenance=st.slider("Maintenance",0,100,70)
                officer=st.text_input("Inspector / verifying officer",value="Field Inspector")
                remarks=st.text_area("Verification remarks",placeholder="Record evidence, defects, corrective actions, GPS/identity checks...")
                expiry=st.date_input("Verification valid until",value=(datetime.now()+timedelta(days=180)).date())
                decision=st.radio("Decision",["Approve as Verified","Reject / Send for Correction"],horizontal=True)
                submit=st.form_submit_button("Complete verification",type="primary")
            if submit:
                new_status="Verified" if decision.startswith("Approve") else "Rejected"
                if not officer.strip():
                    st.error("Inspector / verifying officer is required.")
                    st.stop()
                if not remarks.strip():
                    st.error("Verification remarks are required for an audit-ready decision.")
                    st.stop()
                if expiry < datetime.now().date():
                    st.error("Verification expiry cannot be in the past.")
                    st.stop()
                vals={"cleanliness":clean,"safety":safety,"usability":usability,"water":water,
                      "lighting":lighting,"accessibility":accessibility,"soap":soap,"maintenance":maintenance}
                score=calculate_score(**vals)
                cdb=get_db(); cur=cdb.cursor()
                cur.execute("""UPDATE toilets SET cleanliness=?,safety=?,usability=?,water=?,lighting=?,soap=?,
                    accessibility=?,overall=?,status=?,verification_status=?,verified_by=?,verified_at=?,verification_expiry=?
                    WHERE id=?""",
                    (clean,safety,usability,int(water>=60),int(lighting>=60),int(soap>=60),int(accessibility>=60),
                     score,score_status(score,new_status),new_status,officer.strip(),
                     datetime.now().isoformat(timespec="minutes"),str(expiry),tid))
                cur.execute("INSERT INTO verification_log(toilet_id,action,officer,remarks,timestamp) VALUES(?,?,?,?,?)",
                            (tid,new_status,officer.strip(),remarks.strip(),datetime.now().isoformat(timespec="minutes")))
                cdb.commit(); cdb.close(); refresh()
                st.success(f"Verification completed. New facility score: {score}/100.")
                st.rerun()
        else:
            st.info("No facilities are currently in this verification queue.")

# ============================================================
# IMAGE INSPECTION
# ============================================================
elif page=="Image Inspection":
    page_header("Local Image Inspection","Robust evidence analysis performed entirely on this computer")
    st.markdown('<div class="notice"><b>Privacy:</b> images are processed locally. They are only copied to <code>data/uploads</code> when an inspection is saved.</div>',unsafe_allow_html=True)
    df=load_toilets()
    choices={f"{r.id} · {r.name} · {r.city}":int(r.id) for _,r in df.iterrows()}
    selected=st.selectbox("Toilet location",list(choices.keys()))
    tid=choices[selected]
    file=st.file_uploader("Upload inspection image",type=["jpg","jpeg","png","webp"],help="Maximum 200 MB per file.")
    if file:
        try:
            result=analyze_image(file)
            left,right=st.columns([1.1,1])
            with left:
                st.image(result["image"],caption=file.name,use_container_width=True)
                st.caption(f"SHA-256: {result['sha'][:24]}…")
            with right:
                st.markdown(f'<div class="card"><div class="kpi-label">LOCAL INSPECTION EVIDENCE SCORE</div><div class="score-large">{result["score"]}/100</div><div class="muted">Risk signal {result["risk"]}/100 · Image quality {result["quality"]}/100</div></div>',unsafe_allow_html=True)
                metrics=[("Brightness",result["brightness"]),("Contrast",result["contrast"]),("Sharpness",result["sharpness"]),
                         ("Entropy",result["entropy"]),("Dark area",f'{result["dark"]}%'),("Overexposed",f'{result["bright"]}%'),
                         ("Stain-like area",f'{result["stain"]}%'),("Edge density",f'{result["edge"]}%')]
                grid=st.columns(2)
                for i,(label,val) in enumerate(metrics):
                    grid[i%2].markdown(f'<div class="feature"><div class="feature-label">{label}</div><div class="feature-value">{val}</div></div>',unsafe_allow_html=True)
            rec_class = "good" if result["score"] >= 80 else ("warn" if result["score"] >= 60 else "risk")
            st.markdown(f'<div class="card"><span class="badge {rec_class}">{result["recommendation"]}</span><div style="margin-top:7px;font-size:13px;font-weight:700">{result["recommendation_detail"]}</div></div>',unsafe_allow_html=True)
            st.markdown('<div class="section-title">Feature profile</div>',unsafe_allow_html=True)
            profile=pd.DataFrame({"Feature":["Exposure","Contrast","Sharpness","Entropy","Low dark area","Low overexposure","Low stain signal","Low edge signal"],
                "Score":[max(0,100-abs(result["brightness"]-150)/1.1),min(100,result["contrast"]*2),min(100,result["sharpness"]/7),
                         min(100,result["entropy"]/8*100),max(0,100-result["dark"]*2),max(0,100-result["bright"]*2),
                         max(0,100-result["stain"]*3.2),max(0,100-result["edge"]*1.7)]})
            fig=px.bar(profile,x="Feature",y="Score",range_y=[0,100],height=320)
            fig.update_layout(margin=dict(l=0,r=0,t=0,b=0),xaxis_title="",yaxis_title="Normalized signal")
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
            st.markdown('<div class="notice"><b>Important:</b> this is an image-evidence heuristic. It does not certify hygiene, safety, medical risk or structural compliance.</div>',unsafe_allow_html=True)
            if st.button("Save inspection & update facility score",type="primary",use_container_width=True):
                raw=file.getvalue()
                ext=Path(file.name).suffix.lower() or ".jpg"
                path=UPLOAD_DIR/f"{tid}_{result['sha'][:12]}{ext}"
                path.write_bytes(raw)
                c=get_db(); cur=c.cursor()
                cur.execute("""INSERT INTO inspections(toilet_id,filename,sha256,score,quality,risk_signal,brightness,contrast,sharpness,
                    entropy,dark_pct,bright_pct,stain_pct,edge_pct,analyzed_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (tid,file.name,result["sha"],result["score"],result["quality"],result["risk"],result["brightness"],result["contrast"],
                     result["sharpness"],result["entropy"],result["dark"],result["bright"],result["stain"],result["edge"],
                     datetime.now().isoformat(timespec="minutes")))
                row=cur.execute("SELECT cleanliness,safety,usability,verification_status FROM toilets WHERE id=?",(tid,)).fetchone()
                # Image evidence is supporting evidence only. It never directly
                # replaces a field inspector's cleanliness rating.
                c.commit(); c.close(); refresh()
                st.success("Inspection evidence saved locally. Facility score remains based on operational factors and verification data.")
                st.rerun()
        except Exception as e:
            st.error("The image could not be analyzed safely.")
            st.info("Please upload a readable JPG, PNG or WEBP image. The application validates image dimensions and protects all OpenCV operations.")
            st.code(str(e))

# ============================================================
# CITIZEN REPORTS
# ============================================================
elif page=="Citizen Reports":
    page_header("Citizen Reports","Capture issues, prioritize severity and maintain an auditable resolution trail")
    df=load_toilets(); choices={f"{r.id} · {r.name} · {r.city}":int(r.id) for _,r in df.iterrows()}
    with st.form("report"):
        a,b=st.columns(2)
        with a:
            loc=st.selectbox("Facility",list(choices.keys()))
            category=st.selectbox("Issue category",["Cleanliness","Water","Lighting","Safety","Accessibility","Damage","Odour","Other"])
        with b:
            severity=st.select_slider("Severity",["Low","Medium","High","Critical"],value="Medium")
            description=st.text_area("Issue description")
        submit=st.form_submit_button("Submit report",type="primary")
    if submit:
        if not description.strip(): st.error("Please provide a description.")
        else:
            c=get_db(); cur=c.cursor()
            tid=choices[loc]
            cur.execute("INSERT INTO reports(toilet_id,category,severity,description,created_at) VALUES(?,?,?,?,?)",
                        (tid,category,severity,description.strip(),datetime.now().isoformat(timespec="minutes")))
            cur.execute("UPDATE toilets SET reports=reports+1 WHERE id=?",(tid,))
            c.commit(); c.close(); refresh(); st.success("Report submitted locally.")
    c=get_db()
    reports=pd.read_sql_query("""SELECT r.id,t.name,t.city,r.category,r.severity,r.description,r.created_at,
        CASE WHEN r.resolved=1 THEN 'Resolved' ELSE 'Open' END status
        FROM reports r JOIN toilets t ON t.id=r.toilet_id ORDER BY r.id DESC""",c)
    c.close()
    st.dataframe(reports,use_container_width=True,hide_index=True)

# ============================================================
# CLEANING OPERATIONS
# ============================================================
elif page=="Cleaning Operations":
    page_header("Cleaning Operations","Track cleaning rounds, contractors, condition and follow-up actions")
    df=load_toilets(); choices={f"{r.id} · {r.name} · {r.city}":int(r.id) for _,r in df.iterrows()}
    with st.form("cleaning"):
        a,b=st.columns(2)
        with a:
            loc=st.selectbox("Facility",list(choices.keys()))
            date=st.date_input("Cleaning date",datetime.now().date())
        with b:
            team=st.text_input("Cleaning team / contractor")
            condition=st.selectbox("Post-cleaning condition",["Excellent","Good","Fair","Poor"])
        notes=st.text_area("Operational notes")
        submit=st.form_submit_button("Record cleaning",type="primary")
    if submit:
        tid=choices[loc]; c=get_db(); cur=c.cursor()
        cur.execute("INSERT INTO cleanings(toilet_id,cleaned_at,team,condition,notes) VALUES(?,?,?,?,?)",
                    (tid,str(date),team.strip(),condition,notes.strip()))
        row=cur.execute("SELECT cleanliness,safety,usability,verification_status FROM toilets WHERE id=?",(tid,)).fetchone()
        boost={"Excellent":8,"Good":5,"Fair":2,"Poor":0}[condition]
        clean=min(100,row[0]+boost)
        score=calculate_score(clean,row[1],row[2],70,70,70,70,70)
        cur.execute("UPDATE toilets SET cleanliness=?,overall=?,last_cleaned=?,status=? WHERE id=?",
                    (clean,score,str(date),score_status(score,row[3]),tid))
        c.commit(); c.close(); refresh(); st.success("Cleaning activity recorded.")
    c=get_db()
    logs=pd.read_sql_query("""SELECT c.id,t.name,t.city,c.cleaned_at,c.team,c.condition,c.notes
        FROM cleanings c JOIN toilets t ON t.id=c.toilet_id ORDER BY c.id DESC""",c)
    c.close()
    st.dataframe(logs,use_container_width=True,hide_index=True)

# ============================================================
# ANALYTICS
# ============================================================
elif page=="Analytics":
    page_header("Analytics","Benchmark cities, identify operational gaps and support resource allocation")
    df=load_toilets()
    a,b,c=st.columns(3)
    with a:
        fig=px.histogram(df,x="overall",nbins=10,range_x=[20,100],height=300)
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0),xaxis_title="Score (20–100)",yaxis_title="Facilities")
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    with b:
        av=df[["cleanliness","safety","usability"]].mean().round(1).reset_index()
        av.columns=["Dimension","Score"]
        fig=px.bar(av,x="Dimension",y="Score",range_y=[0,100],height=300)
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    with c:
        v=df.verification_status.value_counts().reset_index()
        v.columns=["Verification","Facilities"]
        fig=px.pie(v,names="Verification",values="Facilities",hole=.6,height=300)
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    city=df.groupby(["city","state"],as_index=False).agg(Facilities=("id","count"),AverageScore=("overall","mean"),
        Cleanliness=("cleanliness","mean"),Safety=("safety","mean"),Usability=("usability","mean"),Reports=("reports","sum"))
    for x in ["AverageScore","Cleanliness","Safety","Usability"]: city[x]=city[x].round(1)
    st.markdown('<div class="section-title">City benchmarking</div>',unsafe_allow_html=True)
    st.dataframe(city.sort_values("AverageScore",ascending=False),use_container_width=True,hide_index=True)
    st.download_button("Export city analytics CSV",city.to_csv(index=False).encode(),"civicclean_city_analytics.csv","text/csv")

# ============================================================
# REGISTRY
# ============================================================
elif page=="Registry":
    page_header("Facility Registry","Create, maintain and govern the national public-toilet inventory")
    st.markdown('<div class="notice"><b>Registry principle:</b> every new facility starts as <b>Pending Verification</b>. It cannot appear as a verified civic facility until an inspector or ULB administrator completes the verification workflow.</div>',unsafe_allow_html=True)
    with st.form("registry"):
        a,b=st.columns(2)
        with a:
            name=st.text_input("Facility name")
            city=st.text_input("City")
            state=st.text_input("State / UT")
            ward=st.text_input("Ward / administrative area")
            address=st.text_input("Address")
        with b:
            lat=st.number_input("Latitude",value=18.5204,format="%.6f")
            lon=st.number_input("Longitude",value=73.8567,format="%.6f")
            access=st.checkbox("Accessible facility")
            women=st.checkbox("Women facility",value=True)
            men=st.checkbox("Men facility",value=True)
            hours=st.text_input("Operating hours","06:00–22:00")
            owner=st.text_input("Owner / ULB","Municipal / ULB")
        submit=st.form_submit_button("Register facility",type="primary")
    if submit:
        if not name.strip() or not city.strip() or not state.strip():
            st.error("Facility name, city and state are required.")
        else:
            c=get_db(); cur=c.cursor(); now=datetime.now().isoformat(timespec="minutes")
            score=calculate_score(50,50,50,50,50,50,50,50)
            cur.execute("""INSERT INTO toilets(
                name,city,state,ward,address,lat,lon,accessibility,women,men,water,lighting,soap,
                hours,owner,cleanliness,safety,usability,overall,status,verification_status,last_cleaned,reports,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (name.strip(),city.strip(),state.strip(),ward.strip(),address.strip(),lat,lon,int(access),int(women),int(men),
                 0,0,0,hours.strip(),owner.strip(),50,50,50,score,score_status(score,"Pending"),"Pending",
                 "Not verified",0,now))
            c.commit(); c.close(); refresh()
            st.success("Facility registered. Verification is now required before it is treated as verified.")
            st.rerun()

    df=load_toilets()
    out=df[["id","name","city","state","ward","overall","status","verification_status","verified_by","verification_expiry"]].copy()
    out.columns=["ID","Facility","City","State","Ward","Score","Score Status","Verification","Verified By","Valid Until"]
    st.dataframe(out,use_container_width=True,hide_index=True)
    st.download_button("Export national registry CSV",df.to_csv(index=False).encode(),"civicclean_india_registry.csv","text/csv")

st.markdown('<div style="text-align:center;color:#94a3b8;font-size:11px;margin-top:35px">CivicClean India · Local-first civic sanitation intelligence · No external APIs required</div>',unsafe_allow_html=True)
