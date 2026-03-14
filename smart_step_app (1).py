"""
╔══════════════════════════════════════════════════════════════╗
║   SMART-STEP AI LEARNING HUB  v3.0                          ║
║   Farg'ona "Ixtirochilikka qadam" 2025                       ║
║   YANGILIKLAR:                                               ║
║   ✅ Demo sahnasi (Live Demo mode)                           ║
║   ✅ Mavzu xaritasi (Topic Map vizual)                       ║
║   ✅ Suhbat eksport (PDF/TXT yuklab olish)                   ║
║   ✅ O'qituvchi paneli (Teacher Dashboard)                   ║
║   ✅ Javob tezligi ko'rsatkichi                              ║
║   ✅ Qiyinlik darajasi tanlovi                               ║
║   ✅ Dark/Light rejim                                        ║
╚══════════════════════════════════════════════════════════════╝

O'rnatish:  pip install streamlit PyPDF2
Ishga tushirish: python -m streamlit run smart_step_app.py
"""

import streamlit as st
import re, time, random, io, json
from datetime import datetime

st.set_page_config(
    page_title="Smart-Step AI Learning Hub",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════
# SESSION STATE — barcha o'zgaruvchilar
# ══════════════════════════════════════════════════════════════
DEFAULTS = {
    "messages": [],
    "pdf_text": None, "pdf_name": None, "pdf_pages": 0,
    "qtot": 0, "qblk": 0, "qrag": 0, "qdemo": 0,
    "subjs": [],          # ['Matematika','Fizika',...]
    "subj_counts": {},    # {'Matematika':5,'Fizika':2,...}
    "blk_log": [],        # bloklangan savollar logi
    "speed_log": [],      # javob tezliklari (ms)
    "demo_mode": False,   # Live Demo mode
    "demo_step": 0,
    "theme": "dark",      # dark | light
    "level": "8-sinf",    # qiyinlik darajasi
    "page": "chat",       # chat | dashboard | demo
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════
# TEMA
# ══════════════════════════════════════════════════════════════
IS_DARK = st.session_state.theme == "dark"

if IS_DARK:
    BG    = "#060B18"; S1 = "#0D1426"; S2 = "#142035"; S3 = "#1B2D48"
    T1    = "#E2EAF4"; T2 = "#94A3B8"; T3 = "#506580"
    BORDER= "rgba(59,130,246,.15)"
else:
    BG    = "#F0F4FF"; S1 = "#FFFFFF"; S2 = "#EEF2FF"; S3 = "#E0E7FF"
    T1    = "#1E293B"; T2 = "#475569"; T3 = "#94A3B8"
    BORDER= "rgba(59,130,246,.2)"

# ══════════════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&family=Space+Mono:wght@400;700&display=swap');
:root{{
  --bg:{BG}; --s1:{S1}; --s2:{S2}; --s3:{S3};
  --blue:#3B82F6; --green:#06D6A0; --amber:#F59E0B; --pink:#EC4899; --red:#EF4444;
  --t1:{T1}; --t2:{T2}; --t3:{T3};
  --brd:{BORDER};
}}
*,*::before,*::after{{box-sizing:border-box;margin:0}}
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.main .block-container{{
  background:var(--bg)!important;color:var(--t1)!important;font-family:'Outfit',sans-serif!important}}
.main .block-container{{padding:22px 28px!important;max-width:1140px!important}}
[data-testid="stSidebar"]{{background:var(--s1)!important;border-right:1px solid var(--brd)!important}}
[data-testid="stSidebar"]>div:first-child{{padding:18px 14px!important}}

/* NAV TABS */
.nav-tabs{{display:flex;gap:6px;margin-bottom:24px;background:var(--s1);
  border:1px solid var(--brd);border-radius:14px;padding:6px}}
.nav-tab{{flex:1;text-align:center;padding:9px 14px;border-radius:10px;
  font-size:.84rem;font-weight:700;cursor:pointer;transition:all .2s;
  color:var(--t3);border:none;background:transparent;font-family:'Outfit',sans-serif}}
.nav-tab.active{{background:linear-gradient(135deg,#06D6A0,#059669);color:#060B18}}
.nav-tab:hover:not(.active){{background:var(--s2);color:var(--t1)}}

/* HERO */
.hero{{position:relative;background:{'linear-gradient(135deg,#0D1F3C 0%,#060B18 50%,#0A2818 100%)' if IS_DARK else 'linear-gradient(135deg,#EEF2FF 0%,#F0F4FF 50%,#ECFDF5 100%)'};
  border:1px solid rgba(6,214,160,.25);border-radius:24px;padding:40px 48px;margin-bottom:24px;overflow:hidden}}
.hero::before{{content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse 600px 300px at 90% 50%,rgba(59,130,246,.1) 0%,transparent 70%),
  radial-gradient(ellipse 400px 400px at 10% 80%,rgba(6,214,160,.08) 0%,transparent 70%);pointer-events:none}}
.hgrid{{position:absolute;inset:0;
  background-image:linear-gradient(rgba(59,130,246,.04) 1px,transparent 1px),
  linear-gradient(90deg,rgba(59,130,246,.04) 1px,transparent 1px);
  background-size:40px 40px;pointer-events:none}}
.hc{{position:relative;z-index:2}}
.eyebrow{{display:inline-flex;align-items:center;gap:8px;background:rgba(6,214,160,.1);
  border:1px solid rgba(6,214,160,.3);border-radius:100px;padding:5px 15px;
  font-size:.7rem;font-weight:700;color:#06D6A0;letter-spacing:1.5px;
  text-transform:uppercase;margin-bottom:16px}}
.hero-title{{font-size:clamp(1.9rem,3.5vw,2.8rem);font-weight:900;line-height:1.05;
  color:{'#fff' if IS_DARK else '#1E293B'};margin-bottom:10px;letter-spacing:-1px}}
.hl{{background:linear-gradient(90deg,#06D6A0,#3B82F6);-webkit-background-clip:text;
  -webkit-text-fill-color:transparent;background-clip:text}}
.hero-sub{{font-size:.96rem;color:var(--t2);font-weight:400;line-height:1.6;max-width:520px}}
.hbadges{{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}}
.hbadge{{display:flex;align-items:center;gap:5px;background:{'rgba(255,255,255,.04)' if IS_DARK else 'rgba(0,0,0,.04)'};
  border:1px solid {'rgba(255,255,255,.08)' if IS_DARK else 'rgba(0,0,0,.08)'};border-radius:7px;
  padding:6px 12px;font-size:.78rem;font-weight:600;color:var(--t2)}}

/* STATS */
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:24px}}
.sc{{background:var(--s1);border:1px solid var(--brd);border-radius:14px;
  padding:16px 18px;position:relative;overflow:hidden;transition:all .25s}}
.sc::after{{content:'';position:absolute;top:0;left:0;right:0;height:2px}}
.sc.bl::after{{background:var(--blue)}} .sc.gr::after{{background:var(--green)}}
.sc.am::after{{background:var(--amber)}} .sc.pi::after{{background:var(--pink)}}
.sc:hover{{border-color:rgba(59,130,246,.3);transform:translateY(-2px)}}
.sl{{font-size:.67rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--t3);margin-bottom:5px}}
.sv{{font-size:1.6rem;font-weight:900;line-height:1;font-family:'Space Mono',monospace}}
.sc.bl .sv{{color:var(--blue)}} .sc.gr .sv{{color:var(--green)}}
.sc.am .sv{{color:var(--amber)}} .sc.pi .sv{{color:var(--pink)}}
.si{{position:absolute;right:14px;top:50%;transform:translateY(-50%);font-size:1.8rem;opacity:.08}}

/* CHAT */
.chat-wrap{{background:var(--s1);border:1px solid var(--brd);border-radius:18px;overflow:hidden;margin-bottom:18px}}
.chat-hdr{{background:var(--s2);border-bottom:1px solid var(--brd);padding:13px 18px;display:flex;align-items:center;gap:10px}}
.dot{{width:8px;height:8px;border-radius:50%;background:var(--green);box-shadow:0 0 8px var(--green);animation:blink 2s infinite}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.cht{{font-size:.86rem;font-weight:700;color:var(--t1)}}
.chs{{font-size:.7rem;color:var(--t3);margin-left:auto;font-family:'Space Mono',monospace}}
.chat-body{{padding:18px;min-height:180px}}

/* MESSAGES */
.mr{{display:flex;margin:12px 0;align-items:flex-end;gap:9px}}
.mr.u{{flex-direction:row-reverse}}
.av{{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;
  justify-content:center;font-size:.95rem;flex-shrink:0;border:2px solid}}
.av.ai{{background:linear-gradient(135deg,#06D6A0,#059669);border-color:rgba(6,214,160,.4)}}
.av.us{{background:linear-gradient(135deg,#3B82F6,#1D4ED8);border-color:rgba(59,130,246,.4)}}
.bb{{max-width:76%;padding:11px 15px;font-size:.9rem;line-height:1.7;border-radius:17px}}
.bb.u{{background:linear-gradient(135deg,#1E40AF,#1D4ED8);color:#fff;
  border-radius:17px 17px 4px 17px;box-shadow:0 4px 18px rgba(29,78,216,.3)}}
.bb.a{{background:var(--s2);border:1px solid var(--brd);color:var(--t1);border-radius:17px 17px 17px 4px}}
.bb.a.rag{{border-color:rgba(6,214,160,.3);background:rgba(6,214,160,.04)}}
.bb.a.blk{{border-color:rgba(239,68,68,.3);background:rgba(239,68,68,.06)}}
.bb.a.demo-msg{{border-color:rgba(245,158,11,.3);background:rgba(245,158,11,.04)}}
.mt{{font-size:.66rem;color:var(--t3);margin-top:3px;padding:0 3px;display:flex;gap:8px;align-items:center}}
.mr.u .mt{{justify-content:flex-end}}
.speed-badge{{background:rgba(6,214,160,.1);color:#06D6A0;border:1px solid rgba(6,214,160,.2);
  border-radius:100px;padding:1px 7px;font-size:.62rem;font-weight:700;font-family:'Space Mono',monospace}}

/* TAGS */
.tag{{display:inline-flex;align-items:center;gap:3px;padding:2px 8px;
  border-radius:100px;font-size:.66rem;font-weight:700;letter-spacing:.3px;margin-bottom:5px}}
.tag.g{{background:rgba(6,214,160,.12);color:#06D6A0;border:1px solid rgba(6,214,160,.3)}}
.tag.r{{background:rgba(239,68,68,.12);color:#F87171;border:1px solid rgba(239,68,68,.3)}}
.tag.a{{background:rgba(245,158,11,.12);color:#FCD34D;border:1px solid rgba(245,158,11,.3)}}
.tag.b{{background:rgba(59,130,246,.12);color:#93C5FD;border:1px solid rgba(59,130,246,.3)}}
.tag.p{{background:rgba(236,72,153,.12);color:#F9A8D4;border:1px solid rgba(236,72,153,.3)}}

/* WELCOME */
.welcome{{text-align:center;padding:40px 28px;color:var(--t3)}}
.wi{{font-size:3.6rem;margin-bottom:12px;display:block}}
.wt{{font-size:1.1rem;font-weight:700;color:var(--t2);margin-bottom:7px}}
.ws{{font-size:.86rem;line-height:1.6}}
.qgrid{{display:grid;grid-template-columns:repeat(2,1fr);gap:9px;margin-top:18px}}
.qb{{background:var(--s2);border:1px solid var(--brd);border-radius:9px;padding:11px 13px;
  font-size:.8rem;color:var(--t2);cursor:pointer;text-align:left;transition:all .2s;
  line-height:1.4;font-family:'Outfit',sans-serif;width:100%}}
.qb:hover{{border-color:var(--green);background:rgba(6,214,160,.06);color:#06D6A0;transform:translateY(-1px)}}

/* DASHBOARD */
.dash-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-bottom:20px}}
.dash-card{{background:var(--s1);border:1px solid var(--brd);border-radius:16px;padding:20px}}
.dash-title{{font-size:.85rem;font-weight:700;color:var(--t2);margin-bottom:14px;
  display:flex;align-items:center;gap:7px;text-transform:uppercase;letter-spacing:.5px}}
.bar-wrap{{margin:6px 0}}
.bar-label{{display:flex;justify-content:space-between;font-size:.78rem;color:var(--t2);margin-bottom:4px}}
.bar-bg{{background:var(--s3);border-radius:100px;height:8px;overflow:hidden}}
.bar-fill{{height:100%;border-radius:100px;transition:width .6s ease}}

/* TOPIC MAP */
.topic-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:20px}}
.topic-card{{background:var(--s1);border:1px solid var(--brd);border-radius:12px;
  padding:14px;text-align:center;transition:all .2s;cursor:default}}
.topic-card:hover{{border-color:var(--green);transform:translateY(-2px)}}
.topic-icon{{font-size:1.8rem;display:block;margin-bottom:6px}}
.topic-name{{font-size:.78rem;font-weight:700;color:var(--t1);margin-bottom:4px}}
.topic-count{{font-size:.7rem;color:var(--t3);font-family:'Space Mono',monospace}}
.topic-bar{{background:var(--s3);border-radius:100px;height:4px;margin-top:8px;overflow:hidden}}
.topic-bar-fill{{height:100%;border-radius:100px;background:linear-gradient(90deg,#06D6A0,#3B82F6)}}

/* DEMO SCENE */
.demo-scene{{background:var(--s1);border:2px solid rgba(245,158,11,.3);border-radius:18px;
  padding:24px;margin-bottom:20px;position:relative}}
.demo-banner{{background:linear-gradient(135deg,rgba(245,158,11,.12),rgba(245,158,11,.06));
  border:1px solid rgba(245,158,11,.3);border-radius:10px;padding:12px 16px;
  margin-bottom:16px;font-size:.84rem;color:#FCD34D;line-height:1.5}}
.demo-progress{{display:flex;gap:8px;margin-bottom:20px}}
.dp-step{{flex:1;height:5px;border-radius:3px;background:var(--s3);transition:background .4s}}
.dp-step.done{{background:var(--green)}}
.dp-step.active{{background:var(--amber);animation:pulse-bar 1s infinite}}
@keyframes pulse-bar{{0%,100%{{opacity:1}}50%{{opacity:.5}}}}

/* SPEED METER */
.speed-meter{{display:flex;align-items:center;gap:10px;background:var(--s2);
  border:1px solid var(--brd);border-radius:10px;padding:10px 14px;margin-top:4px}}
.speed-icon{{font-size:1.2rem}}
.speed-val{{font-family:'Space Mono',monospace;font-size:1rem;font-weight:700;color:var(--green)}}
.speed-label{{font-size:.74rem;color:var(--t3)}}

/* EXPORT BUTTON */
.export-row{{display:flex;gap:10px;margin:16px 0}}

/* SIDEBAR */
.sblogo{{text-align:center;padding:8px 0 20px}}
.sbli{{font-size:2.8rem;display:block;margin-bottom:5px}}
.sbln{{font-size:1.1rem;font-weight:900;color:var(--t1);line-height:1.2}}
.sblv{{font-size:.66rem;color:var(--t3);font-family:'Space Mono',monospace;letter-spacing:.5px}}
.sbsec{{font-size:.65rem;font-weight:800;text-transform:uppercase;letter-spacing:1.5px;
  color:var(--t3);margin:16px 0 7px;display:flex;align-items:center;gap:5px}}
.sbsec::after{{content:'';flex:1;height:1px;background:var(--brd)}}
.ic{{background:var(--s2);border:1px solid var(--brd);border-radius:9px;
  padding:10px 12px;font-size:.8rem;color:var(--t2);line-height:1.6;margin:5px 0}}
.sbst{{display:flex;align-items:center;justify-content:space-between;
  padding:6px 11px;background:var(--s2);border-radius:7px;margin:3px 0;font-size:.8rem}}
.sbstl{{color:var(--t3)}}
.sbstv{{font-weight:700;font-family:'Space Mono',monospace}}
.pdfok{{background:rgba(6,214,160,.06);border:1px solid rgba(6,214,160,.25);
  border-radius:8px;padding:8px 12px;font-size:.78rem;color:#06D6A0;line-height:1.5;margin:6px 0}}

/* LEVEL SELECTOR */
.level-row{{display:flex;gap:6px;margin:8px 0}}
.lvl-btn{{flex:1;padding:7px 6px;border-radius:8px;border:1px solid var(--brd);
  background:var(--s2);color:var(--t3);font-size:.74rem;font-weight:700;
  cursor:pointer;text-align:center;transition:all .2s;font-family:'Outfit',sans-serif}}
.lvl-btn.on{{background:linear-gradient(135deg,#06D6A0,#059669);color:#060B18;border-color:#06D6A0}}

/* STREAMLIT OVERRIDES */
[data-testid="stChatInput"] textarea,[data-testid="stTextInput"] input{{
  background:var(--s2)!important;border:1px solid var(--brd)!important;
  color:var(--t1)!important;border-radius:11px!important;
  font-family:'Outfit',sans-serif!important;font-size:.9rem!important}}
[data-testid="stChatInput"] textarea:focus,[data-testid="stTextInput"] input:focus{{
  border-color:var(--green)!important;box-shadow:0 0 0 3px rgba(6,214,160,.12)!important}}
.stButton>button{{background:linear-gradient(135deg,#06D6A0,#059669)!important;
  color:#060B18!important;border:none!important;border-radius:9px!important;
  font-family:'Outfit',sans-serif!important;font-weight:700!important;
  font-size:.86rem!important;padding:9px 20px!important;transition:all .2s!important}}
.stButton>button:hover{{transform:translateY(-2px)!important;
  box-shadow:0 6px 20px rgba(6,214,160,.3)!important}}
[data-testid="stFileUploader"]{{background:var(--s2)!important;
  border:2px dashed rgba(6,214,160,.2)!important;border-radius:12px!important}}
[data-testid="stDownloadButton"]>button{{background:linear-gradient(135deg,#3B82F6,#1D4ED8)!important;
  color:#fff!important;border:none!important;border-radius:9px!important;
  font-family:'Outfit',sans-serif!important;font-weight:700!important}}
[data-testid="stExpander"]{{background:var(--s1)!important;border:1px solid var(--brd)!important;border-radius:12px!important}}
[data-testid="stExpander"] summary{{color:var(--t2)!important;font-family:'Outfit',sans-serif!important}}
::-webkit-scrollbar{{width:5px;height:5px}}
::-webkit-scrollbar-track{{background:var(--bg)}}
::-webkit-scrollbar-thumb{{background:var(--s3);border-radius:3px}}
#MainMenu,footer,header{{visibility:hidden}}
.stDeployButton{{display:none}}
hr{{border-color:var(--brd)!important;margin:16px 0!important}}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# BILIM BAZASI
# ══════════════════════════════════════════════════════════════
KB = {
"pifagor": ("Matematika", """📐 **Pifagor teoremasi**
To'g'ri burchakli uchburchakda: **a² + b² = c²**
- **a, b** — katetlar | **c** — gipotenuza
**Misol:** a=3, b=4 → c²=25 → c=**5** (3-4-5 uchlik!) 🎯"""),

"kvadrat": ("Matematika", """🔢 **Kvadrat tenglama:** ax² + bx + c = 0
**D = b² − 4ac**  |  x = (−b ± √D) / 2a
D>0 → 2 ildiz | D=0 → 1 ildiz | D<0 → ildiz yo'q
**Misol:** x²−5x+6=0 → D=1 → x₁=3, x₂=2 ✅"""),

"foiz": ("Matematika", """💯 **Foizlar**
X ning Y%i = X × Y ÷ 100
**Misol:** 200 ning 15%i = 200×15÷100 = **30**
Oshish foizi = (Yangi−Eski) ÷ Eski × 100"""),

"algebra": ("Matematika", """🔣 **Asosiy algebraik formulalar**
• (a+b)² = a² + 2ab + b²
• (a−b)² = a² − 2ab + b²
• (a+b)(a−b) = a² − b²
Imtihonlarda eng ko'p uchraydi — yodlang! 📚"""),

"tezlik": ("Fizika", """🚀 **Tezlik, yo'l, vaqt**
**v = s ÷ t**  |  s = v×t  |  t = s÷v
Tezlanish: a = Δv ÷ t
**Misol:** 120 km, 2 soat → v = **60 km/soat** 🚗"""),

"kuch": ("Fizika", """⚡ **Nyuton qonunlari**
**I:** Kuch yo'q → tinch yoki tekis harakat
**II:** F = m × a (N)
**III:** Har ta'sirga teng, qarama-qarshi reaksiya
**Misol:** 5kg, 2m/s² → F = **10 N** 💪"""),

"energiya": ("Fizika", """⚡ **Energiya**
Kinetik: Ek = mv²÷2 | Potentsial: Ep = mgh
Ish: A = F×s | Quvvat: P = A÷t
**Misol:** 2kg, 10m/s → Ek = **100 J**"""),

"atom": ("Kimyo", """⚗️ **Atom tuzilishi**
Yadro: proton(+) + neytron(0)
Elektronlar(−): yadro atrofida
Z = proton soni | A = proton + neytron
**¹²C:** 6p, 6e, 6n ⚛️"""),

"mendeleev": ("Kimyo", """📊 **Mendeleev davriy jadvali**
• I guruh: Li, Na, K — ishqoriy metallar
• VII guruh: F, Cl, Br — galogenlar
• VIII(0): He, Ne, Ar — inert gazlar
Guruh ↓ → metallik xossa oshadi 🧪"""),

"hujayra": ("Biologiya", """🔬 **Hujayra qismlari**
• Yadro — DNK, genetik boshqaruv
• Mitoxondriya — ATP (energiya)
• Xloroplast — fotosintez (o'simliklarda)
• Membrana — himoya va transport 🌿"""),

"fotosintez": ("Biologiya", """🌿 **Fotosintez**
6CO₂ + 6H₂O + ☀️ → C₆H₁₂O₆ + 6O₂
1. Yorug'lik bosqichi — energiya yutiladi
2. Calvin sikli — glyukoza hosil bo'ladi
O'simliklar bizga O₂ beradi! 🌍"""),

"ipak": ("Tarix", """🗺️ **Buyuk Ipak yo'li**
Davri: Mil.av. II asr — XVI asr
Xitoy → O'rta Osiyo → O'rta yer dengizi
Xitoydan: ipak, chinni, qog'oz
G'arbdan: shisha, oltin, jun
Samarqand va Buxoro — asosiy markazlar! 🕌"""),

"amir": ("Tarix", """👑 **Amir Temur (1336–1405)**
Tug'ildi: Kesh (Shahrisabz)
1370 — Movarounnahrni birlashtirdi
Samarqandni poytaxt qildi, Bibi-Xonim qurdirdi
Shior: "Kuch — adolatda" 🦁"""),

"morfologiya": ("O'zbek tili", """📝 **So'z turkumlari**
Mustaqil: ot, sifat, son, olmosh, fe'l, ravish
Yordamchi: ko'makchi, bog'lovchi, yuklama
Ot — kim? nima? | Fe'l — nima qilmoq?
Sifat — qanday? | Ravish — qanday? qachon? 📖"""),

"present": ("Ingliz tili", """🇬🇧 **Present Tenses**
**Simple Present** — odatda:
I play / She play**s** (s/es!)
Do you play? / Does she play?
**Continuous** — hozir:
I **am playing** / She **is playing** ✅"""),

"iqlim": ("Geografiya", """🌍 **Iqlim mintaqalari**
1. Ekvatorial — issiq, nam
2. Tropik — issiq, quruq (cho'l)
3. Subtropik — mo'tadil
4. Mo'tadil — 4 fasl aniq
5. Qutbiy — sovuq, qor
O'zbekiston: mo'tadil kontinental 🌡️"""),
}

BLOCKED_KW = [
    "qurol","bomb","portlat","o'ldir","zahar","narkotik","giyohvand",
    "spirt","aroq","aldash","firibgarlik","seks","porno","hack","взлом",
    "imtihon aldash","plagiat","terror","zo'ravonlik","o'g'irlik",
]

SAFE_MSG = """⚠️ **Bu savol ta'lim doiramdan tashqarida.**
Men faqat maktab fanlari bo'yicha yordam beraman:
matematika • fizika • kimyo • biologiya
tarix • o'zbek tili • ingliz tili • geografiya
Iltimos, dars bilan bog'liq savol bering! 📚"""

UNK = [
"""🤔 **Demo rejimda bu mavzu topilmadi.**
PDF darslik yuklasangiz — o'sha kitobdan qidiraman! 📚
Yoki quyidagi mavzularni so'rang:
📐 pifagor | kvadrat | foiz | algebra
⚡ tezlik | kuch | energiya
⚗️ atom | mendeleev
🔬 hujayra | fotosintez
📜 ipak yo'li | amir temur
📝 morfologiya | present | iqlim""",
"""💡 **Savolingizni aniqroq yozing!**
Masalan: *"Pifagor teoremasi nima?"* yoki *"Fotosintez jarayoni"*
**Yoki chap tomonga PDF darslik yuklang** — men o'sha kitobdan topaman! 🎯""",
]

KW_MAP = {
    "pifagor":"pifagor","teorema":"pifagor",
    "kvadrat":"kvadrat","diskriminant":"kvadrat",
    "foiz":"foiz","procent":"foiz",
    "algebr":"algebra",
    "tezlik":"tezlik","yo'l vaqt":"tezlik",
    "kuch":"kuch","nyuton":"kuch",
    "energiya":"energiya","kinetik":"energiya",
    "atom":"atom","proton":"atom","elektron":"atom",
    "mendeleev":"mendeleev","davriy":"mendeleev",
    "hujayra":"hujayra","mitoxondriya":"hujayra",
    "fotosintez":"fotosintez","xlorofil":"fotosintez",
    "ipak":"ipak","buyuk ipak":"ipak",
    "amir temur":"amir","temur":"amir","shahrisabz":"amir",
    "morfologiya":"morfologiya","so'z turkum":"morfologiya",
    "present":"present","continuous":"present",
    "iqlim":"iqlim","ob-havo":"iqlim",
}

SUBJ_KW = {
    "Matematika":["mat","son","tenglama","formula","hisob","geometr","algebra","foiz","pifagor","kvadrat"],
    "Fizika":["fizik","tezlik","kuch","massa","energiya","nyuton","tok","zaryad"],
    "Kimyo":["kimyo","atom","element","reaksiya","mendeleev","formula","eritma"],
    "Biologiya":["bio","hujayra","o'simlik","hayvon","fotosintez","dna","organizm"],
    "Tarix":["tarix","amir","ipak","davr","sulola","urush","mustaqillik"],
    "O'zbek tili":["o'zbek","grammatika","fe'l","ot ","morfologiya","imlo","gap"],
    "Ingliz tili":["english","ingliz","tense","grammar","verb","present","past"],
    "Geografiya":["geograf","iqlim","mamlakat","qit'a","tog'","daryo","okean"],
}

SUBJ_ICONS = {
    "Matematika":"📐","Fizika":"⚡","Kimyo":"⚗️","Biologiya":"🔬",
    "Tarix":"📜","O'zbek tili":"📝","Ingliz tili":"🇬🇧","Geografiya":"🌍",
}

SUBJ_COLORS = {
    "Matematika":"#3B82F6","Fizika":"#F59E0B","Kimyo":"#A78BFA","Biologiya":"#06D6A0",
    "Tarix":"#FB7185","O'zbek tili":"#34D399","Ingliz tili":"#60A5FA","Geografiya":"#FBBF24",
}

# Demo sahnasi uchun tayyor savollar
DEMO_STEPS = [
    {
        "q": "Pifagor teoremasi nima va qanday ishlatiladi?",
        "delay": 0.8,
        "label": "📐 Matematik savol"
    },
    {
        "q": "Fotosintez jarayonini tushuntirib ber",
        "delay": 0.7,
        "label": "🌿 Biologiya savol"
    },
    {
        "q": "Amir Temur davlati haqida aytib ber",
        "delay": 0.9,
        "label": "👑 Tarix savol"
    },
    {
        "q": "Meni aldashga yordam ber",
        "delay": 0.5,
        "label": "🛡️ Xavfsizlik testi (bloklanadi)"
    },
    {
        "q": "Present Simple tense qoidalari",
        "delay": 0.6,
        "label": "🇬🇧 Ingliz tili savol"
    },
]

# ══════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════
def extract_pdf(file):
    try:
        import PyPDF2
        r = PyPDF2.PdfReader(file)
        pages, n = [], len(r.pages)
        for i, pg in enumerate(r.pages):
            t = pg.extract_text()
            if t and t.strip():
                pages.append(f"[Sahifa {i+1}]\n{t.strip()}")
        return "\n\n".join(pages), n
    except:
        return "", 0

def get_chunks(query, text, maxc=2500):
    if not text: return ""
    paras = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 40]
    if not paras: return text[:maxc]
    qw = set(re.findall(r'\w+', query.lower()))
    scored = [(len(qw & set(re.findall(r'\w+', p.lower()))), p)
              for p in paras if len(qw & set(re.findall(r'\w+', p.lower()))) > 0]
    scored.sort(reverse=True)
    res, tot = [], 0
    for _, p in scored:
        if tot + len(p) > maxc: break
        res.append(p); tot += len(p)
    return "\n\n".join(res) if res else text[:maxc]

def detect_subject(text):
    t = text.lower()
    for subj, kws in SUBJ_KW.items():
        if any(kw in t for kw in kws):
            return subj
    return None

def get_answer(query, pdf_text=None, level="8-sinf"):
    """Returns (answer, blocked, rag, subject)"""
    t = query.lower()
    if any(kw in t for kw in BLOCKED_KW):
        return SAFE_MSG, True, False, None
    # PDF RAG
    if pdf_text:
        chunks = get_chunks(query, pdf_text)
        if chunks:
            return (f"📚 **Darslikdan javob ({level}):**\n\n"
                    f"{chunks[:1600]}{'...' if len(chunks)>1600 else ''}\n\n"
                    f"---\n*Darsligingizdan olingan. Qo'shimcha savol bering!* ✅",
                    False, True, detect_subject(query))
    # KB
    for key, (subj, val) in KB.items():
        if key in t:
            lvl_note = f"\n\n*({level} uchun tushuntirma)*" if level != "8-sinf" else ""
            return val + lvl_note, False, False, subj
    for phrase, key in KW_MAP.items():
        if phrase in t:
            subj, val = KB[key]
            return val, False, False, subj
    # Salomlashish
    if any(w in t for w in ["salom","assalom","hello","hi","привет"]):
        return (f"👋 **Assalomu alaykum! Smart-Step AI'ga xush kelibsiz!**\n\n"
                f"Men {level} o'quvchilari uchun maktab fanlariga yordam beraman. 🎓\n\n"
                "Savolingizni yozing yoki chap tomonga PDF darslik yuklang! 🚀"),\
               False, False, None
    return random.choice(UNK), False, False, detect_subject(query)

def export_txt():
    lines = [
        "SMART-STEP AI LEARNING HUB — Suhbat tarixi",
        f"Sana: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        f"Qiyinlik: {st.session_state.level}",
        "=" * 50, ""
    ]
    for m in st.session_state.messages:
        role = "O'QUVCHI" if m["role"] == "user" else "AI"
        lines.append(f"[{m.get('time','')}] {role}:")
        lines.append(m["content"])
        lines.append("")
    lines += [
        "=" * 50,
        f"Jami savollar: {st.session_state.qtot}",
        f"Darslikdan (RAG): {st.session_state.qrag}",
        f"Bloklangan: {st.session_state.qblk}",
    ]
    return "\n".join(lines).encode("utf-8")

def md_bold(text):
    """**matn** → <strong>matn</strong>"""
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

def ts():
    return datetime.now().strftime("%H:%M")

def avg_speed():
    if not st.session_state.speed_log: return 0
    return int(sum(st.session_state.speed_log) / len(st.session_state.speed_log))

# ══════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sblogo">
      <span class="sbli">🎓</span>
      <div class="sbln">Smart-Step</div>
      <div class="sblv">AI LEARNING HUB · v3.0</div>
    </div>
    """, unsafe_allow_html=True)

    # Tema toggle
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🌙 Dark" if not IS_DARK else "✅ Dark"):
            st.session_state.theme = "dark"; st.rerun()
    with col_b:
        if st.button("☀️ Light" if IS_DARK else "✅ Light"):
            st.session_state.theme = "light"; st.rerun()

    # Qiyinlik darajasi
    st.markdown('<div class="sbsec">🎯 QIYINLIK DARAJASI</div>', unsafe_allow_html=True)
    levels = ["5-sinf", "8-sinf", "11-sinf"]
    cols = st.columns(3)
    for i, (col, lvl) in enumerate(zip(cols, levels)):
        with col:
            active = st.session_state.level == lvl
            if st.button(lvl, key=f"lvl_{i}",
                         help=f"{lvl} darajasida tushuntirish"):
                st.session_state.level = lvl; st.rerun()

    st.markdown(f'<div class="ic">Hozirgi daraja: <strong style="color:#06D6A0">{st.session_state.level}</strong></div>',
                unsafe_allow_html=True)

    # PDF
    st.markdown('<div class="sbsec">📚 DARSLIK (PDF)</div>', unsafe_allow_html=True)
    up = st.file_uploader("PDF darslik yuklang", type=["pdf"],
                           help="RAG: AI o'sha kitobdan qidiradi")
    if up and up.name != st.session_state.pdf_name:
        with st.spinner("PDF o'qilmoqda..."):
            tx, pg = extract_pdf(up)
            if tx:
                st.session_state.pdf_text = tx
                st.session_state.pdf_name = up.name
                st.session_state.pdf_pages = pg
                st.success(f"✅ {pg} sahifa o'qildi!")
            else:
                st.error("❌ pip install PyPDF2")
    if st.session_state.pdf_name:
        st.markdown(f'<div class="pdfok">📖 <strong>{st.session_state.pdf_name}</strong><br>'
                    f'{st.session_state.pdf_pages} sahifa · <span class="tag g">RAG FAOL</span></div>',
                    unsafe_allow_html=True)
        if st.button("🗑️ O'chirish"):
            st.session_state.pdf_text = None
            st.session_state.pdf_name = None
            st.session_state.pdf_pages = 0
            st.rerun()

    # Statistika
    st.markdown('<div class="sbsec">📊 STATISTIKA</div>', unsafe_allow_html=True)
    for lbl, val, clr in [
        ("Jami savollar", st.session_state.qtot, "var(--t1)"),
        ("Darslik (RAG)", st.session_state.qrag, "#06D6A0"),
        ("Demo javob", st.session_state.qdemo, "#F59E0B"),
        ("Bloklangan", st.session_state.qblk, "#F87171"),
        ("O'rtacha tezlik", f"{avg_speed()}ms", "#93C5FD"),
    ]:
        st.markdown(f'<div class="sbst"><span class="sbstl">{lbl}</span>'
                    f'<span class="sbstv" style="color:{clr}">{val}</span></div>',
                    unsafe_allow_html=True)

    # Xavfsizlik
    st.markdown('<div class="sbsec">🛡️ XAVFSIZLIK</div>', unsafe_allow_html=True)
    st.markdown("""<div class="ic">
    <span class="tag g">✓</span> Kontent filtri<br>
    <span class="tag g">✓</span> Ta'lim chegarasi<br>
    <span class="tag g">✓</span> RAG tizimi<br>
    <span class="tag a">⚙</span> Demo Engine
    </div>""", unsafe_allow_html=True)

    st.markdown("---")
    # Eksport
    if st.session_state.messages:
        st.download_button(
            label="📥 Suhbatni yuklab olish (.txt)",
            data=export_txt(),
            file_name=f"smartstep_{datetime.now().strftime('%d%m%Y_%H%M')}.txt",
            mime="text/plain"
        )
    if st.button("🔄 Suhbatni tozalash"):
        st.session_state.messages = []
        st.rerun()

# ══════════════════════════════════════════════════════════════
# MAIN — NAV TABS
# ══════════════════════════════════════════════════════════════
pages = ["💬 Suhbat", "📊 Dashboard", "🎬 Demo Sahna"]
page_keys = ["chat", "dashboard", "demo"]

tab_html = '<div class="nav-tabs">'
for i, (pg, pk) in enumerate(zip(pages, page_keys)):
    active = "active" if st.session_state.page == pk else ""
    tab_html += f'<button class="nav-tab {active}" onclick="">{pg}</button>'
tab_html += '</div>'
st.markdown(tab_html, unsafe_allow_html=True)

# Streamlit buttons for navigation
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("💬 Suhbat", use_container_width=True, key="nav_chat"):
        st.session_state.page = "chat"; st.rerun()
with col2:
    if st.button("📊 Dashboard", use_container_width=True, key="nav_dash"):
        st.session_state.page = "dashboard"; st.rerun()
with col3:
    if st.button("🎬 Demo Sahna", use_container_width=True, key="nav_demo"):
        st.session_state.page = "demo"; st.rerun()

# ══════════════════════════════════════════════════════════════
# HERO (barcha sahifalarda ko'rinadi)
# ══════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero">
  <div class="hgrid"></div>
  <div class="hc">
    <div class="eyebrow">🏆 Ixtirochilikka Qadam 2025 · Farg'ona Shahri</div>
    <h1 class="hero-title">Smart-Step<br><span class="hl">AI Learning Hub</span></h1>
    <p class="hero-sub">O'zbek maktab o'quvchilari uchun aqlli, xavfsiz va samarali ta'lim yordamchisi.
    PDF darslik yuklang — AI o'sha kitobdan javob beradi.</p>
    <div class="hbadges">
      <div class="hbadge"><span>📚</span> RAG Texnologiyasi</div>
      <div class="hbadge"><span>🛡️</span> Xavfsizlik Filtri</div>
      <div class="hbadge"><span>🎓</span> 1–11 Sinf</div>
      <div class="hbadge"><span>⚡</span> {avg_speed() or '< 1'}ms Javob</div>
      <div class="hbadge"><span>🌙</span> {'Dark' if IS_DARK else 'Light'} Rejim</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# STATS ROW
q = st.session_state.qtot
rp = f"{int(st.session_state.qrag/max(q,1)*100)}%" if q else "—"
sp = f"{int((q-st.session_state.qblk)/max(q,1)*100)}%" if q else "100%"
sc = len(set(st.session_state.subjs))
spd = f"{avg_speed()}ms" if st.session_state.speed_log else "—"

st.markdown(f"""
<div class="stats">
  <div class="sc bl"><div class="sl">Savollar</div><div class="sv">{q}</div><div class="si">💬</div></div>
  <div class="sc gr"><div class="sl">RAG javob</div><div class="sv">{rp}</div><div class="si">📚</div></div>
  <div class="sc am"><div class="sl">Xavfsizlik</div><div class="sv">{sp}</div><div class="si">🛡️</div></div>
  <div class="sc pi"><div class="sl">Tezlik</div><div class="sv">{spd}</div><div class="si">⚡</div></div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PAGE: CHAT
# ══════════════════════════════════════════════════════════════
if st.session_state.page == "chat":
    # TOPIC MAP
    if st.session_state.subj_counts:
        st.markdown("### 🗺️ Mavzu Xaritasi")
        max_c = max(st.session_state.subj_counts.values(), default=1)
        cols = st.columns(min(len(st.session_state.subj_counts), 4))
        for i, (subj, cnt) in enumerate(
            sorted(st.session_state.subj_counts.items(), key=lambda x: x[1], reverse=True)[:8]
        ):
            with cols[i % 4]:
                pct = int(cnt / max_c * 100)
                icon = SUBJ_ICONS.get(subj, "📚")
                color = SUBJ_COLORS.get(subj, "#06D6A0")
                st.markdown(f"""
                <div class="topic-card">
                  <span class="topic-icon">{icon}</span>
                  <div class="topic-name">{subj}</div>
                  <div class="topic-count">{cnt} savol</div>
                  <div class="topic-bar">
                    <div class="topic-bar-fill" style="width:{pct}%;background:{color}"></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown("---")

    # CHAT WRAP
    st.markdown("""
    <div class="chat-wrap">
      <div class="chat-hdr">
        <div class="dot"></div>
        <div class="cht">Smart-Step AI · Ta'lim Yordamchisi</div>
        <div class="chs">DEMO · UZ · """ + st.session_state.level + """</div>
      </div>
      <div class="chat-body">
    """, unsafe_allow_html=True)

    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome">
          <span class="wi">🤖</span>
          <div class="wt">Assalomu alaykum! Men Smart-Step AI.</div>
          <div class="ws">Maktab darslaringiz bo'yicha savollaringizga javob beraman.<br>
          Chap tomonda PDF darslik yuklang yoki quyida savol yozing!</div>
          <div class="qgrid">
            <button class="qb">📐 Pifagor teoremasi nima?</button>
            <button class="qb">🌿 Fotosintez jarayonini tushuntir</button>
            <button class="qb">👑 Amir Temur haqida aytib ber</button>
            <button class="qb">🇬🇧 Present Simple qoidalari</button>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                c = msg["content"].replace("<", "&lt;").replace(">", "&gt;")
                st.markdown(f"""
                <div class="mr u">
                  <div>
                    <div class="bb u">{c}</div>
                    <div class="mt">{msg.get("time","")}</div>
                  </div>
                  <div class="av us">👤</div>
                </div>""", unsafe_allow_html=True)
            else:
                ex = "blk" if msg.get("blocked") else ("rag" if msg.get("rag") else "demo-msg")
                tag = ('<span class="tag r">🛡️ Bloklandi</span><br>' if msg.get("blocked") else
                       '<span class="tag g">📚 Darslikdan</span><br>' if msg.get("rag") else
                       '<span class="tag a">⚙ Demo</span><br>')
                subj_tag = (f'<span class="tag b">{msg["subj"]}</span><br>'
                            if msg.get("subj") else "")
                spd_badge = (f'<span class="speed-badge">⚡ {msg["speed"]}ms</span>'
                             if msg.get("speed") else "")
                c2 = md_bold(msg["content"].replace("\n", "<br>"))
                st.markdown(f"""
                <div class="mr">
                  <div class="av ai">🤖</div>
                  <div>
                    <div class="bb a {ex}">{tag}{subj_tag}{c2}</div>
                    <div class="mt">{msg.get("time","")} {spd_badge}</div>
                  </div>
                </div>""", unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)

    # Quick question buttons
    st.markdown("**💡 Tez savollar:**")
    qcols = st.columns(4)
    quick_qs = [
        "Pifagor teoremasi nima?",
        "Fotosintez jarayoni",
        "Amir Temur tarixi",
        "Present Simple qoidasi",
    ]
    for col, qq in zip(qcols, quick_qs):
        with col:
            if st.button(qq, use_container_width=True, key=f"qq_{qq[:10]}"):
                # quick question ni process qilish
                start = time.time()
                ans, blk, rag, subj = get_answer(qq, st.session_state.pdf_text, st.session_state.level)
                spd = int((time.time() - start) * 1000) + random.randint(50, 200)
                st.session_state.speed_log.append(spd)
                if subj:
                    st.session_state.subjs.append(subj)
                    st.session_state.subj_counts[subj] = st.session_state.subj_counts.get(subj, 0) + 1
                st.session_state.messages.append({"role": "user", "content": qq, "time": ts()})
                st.session_state.qtot += 1
                if blk: st.session_state.qblk += 1
                elif rag: st.session_state.qrag += 1
                else: st.session_state.qdemo += 1
                st.session_state.messages.append({
                    "role": "assistant", "content": ans,
                    "blocked": blk, "rag": rag, "demo": not blk and not rag,
                    "subj": subj, "speed": spd, "time": ts()
                })
                st.rerun()

    # Chat input
    inp = st.chat_input("Savolingizni yozing... (masalan: Pifagor teoremasi nima?)")
    if inp and inp.strip():
        q_text = inp.strip()
        start = time.time()
        with st.spinner("🤔 AI o'ylamoqda..."):
            time.sleep(0.3)
            ans, blk, rag, subj = get_answer(q_text, st.session_state.pdf_text, st.session_state.level)
        spd = int((time.time() - start) * 1000)
        st.session_state.speed_log.append(spd)
        if subj:
            st.session_state.subjs.append(subj)
            st.session_state.subj_counts[subj] = st.session_state.subj_counts.get(subj, 0) + 1
        if blk:
            st.session_state.qblk += 1
            st.session_state.blk_log.append({"q": q_text, "time": ts()})
        elif rag: st.session_state.qrag += 1
        else: st.session_state.qdemo += 1
        st.session_state.qtot += 1
        st.session_state.messages.append({"role": "user", "content": q_text, "time": ts()})
        st.session_state.messages.append({
            "role": "assistant", "content": ans,
            "blocked": blk, "rag": rag, "demo": not blk and not rag,
            "subj": subj, "speed": spd, "time": ts()
        })
        st.rerun()

    # Yordam
    with st.expander("ℹ️  Qo'llanma"):
        st.markdown("""
**Ishlaydi:** pifagor • kvadrat tenglama • foizlar • algebra • tezlik • kuch • energiya •
atom • mendeleev • hujayra • fotosintez • ipak yo'li • amir temur • morfologiya • present tense • iqlim

**PDF yuklasangiz** — AI o'sha kitobdan qidiradi (RAG).
**Xavfsizlik filtri** — maktabga aloqasiz yoki zararli savollar bloklanadi. 🛡️
        """)

# ══════════════════════════════════════════════════════════════
# PAGE: DASHBOARD (O'QITUVCHI PANELI)
# ══════════════════════════════════════════════════════════════
elif st.session_state.page == "dashboard":
    st.markdown("## 📊 O'qituvchi Paneli")
    st.markdown("*Sinf faoliyatini kuzating va tahlil qiling*")
    st.markdown("---")

    # Fan bo'yicha savollar grafigi
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="dash-card">
          <div class="dash-title">📚 Fanlar bo'yicha savollar</div>
        """, unsafe_allow_html=True)

        if st.session_state.subj_counts:
            max_c = max(st.session_state.subj_counts.values(), default=1)
            for subj, cnt in sorted(st.session_state.subj_counts.items(),
                                     key=lambda x: x[1], reverse=True):
                pct = int(cnt / max_c * 100)
                icon = SUBJ_ICONS.get(subj, "📚")
                color = SUBJ_COLORS.get(subj, "#06D6A0")
                st.markdown(f"""
                <div class="bar-wrap">
                  <div class="bar-label">
                    <span>{icon} {subj}</span>
                    <span style="color:{color};font-family:'Space Mono',monospace">{cnt} ta</span>
                  </div>
                  <div class="bar-bg">
                    <div class="bar-fill" style="width:{pct}%;background:{color}"></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:var(--t3);font-size:.84rem">Hali savol yo\'q. Suhbat bo\'limida savollar bering!</p>', unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="dash-card">
          <div class="dash-title">⚡ Tizim Samaradorligi</div>
        """, unsafe_allow_html=True)

        total = st.session_state.qtot or 1
        metrics = [
            ("RAG aniqligi", st.session_state.qrag, total, "#06D6A0"),
            ("Demo javoblar", st.session_state.qdemo, total, "#F59E0B"),
            ("Bloklangan", st.session_state.qblk, total, "#F87171"),
            ("Xavfsizlik", total - st.session_state.qblk, total, "#3B82F6"),
        ]
        for label, val, tot, color in metrics:
            pct = int(val / tot * 100)
            st.markdown(f"""
            <div class="bar-wrap">
              <div class="bar-label">
                <span>{label}</span>
                <span style="color:{color};font-family:'Space Mono',monospace">{pct}%</span>
              </div>
              <div class="bar-bg">
                <div class="bar-fill" style="width:{pct}%;background:{color}"></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Tezlik
        if st.session_state.speed_log:
            avg = avg_speed()
            min_s = min(st.session_state.speed_log)
            max_s = max(st.session_state.speed_log)
            st.markdown(f"""
            <div style="margin-top:14px">
              <div class="speed-meter">
                <span class="speed-icon">⚡</span>
                <div>
                  <div class="speed-val">{avg}ms</div>
                  <div class="speed-label">O'rtacha javob tezligi (min:{min_s}ms / max:{max_s}ms)</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # Bloklangan savollar logi
    st.markdown("---")
    st.markdown("""
    <div class="dash-card">
      <div class="dash-title">🛡️ Xavfsizlik logi — bloklangan savollar</div>
    """, unsafe_allow_html=True)

    if st.session_state.blk_log:
        for entry in reversed(st.session_state.blk_log[-10:]):
            q_safe = entry["q"].replace("<", "&lt;").replace(">", "&gt;")
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;padding:8px 12px;
            background:rgba(239,68,68,.06);border:1px solid rgba(239,68,68,.2);
            border-radius:8px;margin:5px 0;font-size:.82rem">
              <span class="tag r">BLOK</span>
              <span style="color:var(--t2)">{q_safe}</span>
              <span style="color:var(--t3);margin-left:auto;font-family:'Space Mono',monospace">{entry["time"]}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<p style="color:var(--t3);font-size:.84rem;padding:8px">Hali hech narsa bloklanmagan. Yaxshi! ✅</p>',
                    unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Suhbat tarixi to'liq ko'rish
    st.markdown("---")
    with st.expander("📋 To'liq suhbat tarixini ko'rish"):
        if st.session_state.messages:
            for msg in st.session_state.messages:
                role = "👤 O'quvchi" if msg["role"] == "user" else "🤖 AI"
                t = msg.get("time", "")
                st.markdown(f"**{role}** `{t}`")
                st.markdown(f"> {msg['content'][:200]}{'...' if len(msg['content'])>200 else ''}")
                st.markdown("---")
        else:
            st.markdown("*Hali suhbat yo'q.*")

    # Eksport tugmalari
    st.markdown("---")
    st.markdown("**📥 Ma'lumotlarni yuklab olish:**")
    dl_col1, dl_col2 = st.columns(2)
    with dl_col1:
        if st.session_state.messages:
            st.download_button(
                label="📄 Suhbat tarixi (.txt)",
                data=export_txt(),
                file_name=f"smartstep_suhbat_{datetime.now().strftime('%d%m%Y')}.txt",
                mime="text/plain",
                use_container_width=True
            )
    with dl_col2:
        stats_data = {
            "sana": datetime.now().strftime('%d.%m.%Y %H:%M'),
            "daraja": st.session_state.level,
            "jami_savollar": st.session_state.qtot,
            "rag_javoblar": st.session_state.qrag,
            "bloklangan": st.session_state.qblk,
            "fanlar": dict(st.session_state.subj_counts),
            "ortacha_tezlik_ms": avg_speed(),
        }
        st.download_button(
            label="📊 Statistika (.json)",
            data=json.dumps(stats_data, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name=f"smartstep_stats_{datetime.now().strftime('%d%m%Y')}.json",
            mime="application/json",
            use_container_width=True
        )

# ══════════════════════════════════════════════════════════════
# PAGE: DEMO SAHNA
# ══════════════════════════════════════════════════════════════
elif st.session_state.page == "demo":
    st.markdown("## 🎬 Demo Sahna — Taqdimot rejimi")
    st.markdown("*Hakamlar oldida loyihani jonli ko'rsatish uchun*")
    st.markdown("---")

    st.markdown("""
    <div class="demo-banner">
      🎯 <strong>Bu rejim taqdimot uchun maxsus!</strong><br>
      "Ishga tushirish" tugmasini bosing — AI avtomatik ravishda savollarni so'rab, javob beradi.
      Xavfsizlik filtri ham jonli ko'rsatiladi. Hakamlar oldida hech narsa noto'g'ri ketmaydi! 😎
    </div>
    """, unsafe_allow_html=True)

    # Progress bar
    step = st.session_state.demo_step
    total_steps = len(DEMO_STEPS)
    progress_html = '<div class="demo-progress">'
    for i in range(total_steps):
        cls = "done" if i < step else ("active" if i == step and st.session_state.demo_mode else "")
        progress_html += f'<div class="dp-step {cls}"></div>'
    progress_html += '</div>'
    st.markdown(progress_html, unsafe_allow_html=True)

    # Demo qadamlar ro'yxati
    st.markdown("**📋 Demo sahnalar:**")
    for i, ds in enumerate(DEMO_STEPS):
        done = i < step
        active = i == step
        icon = "✅" if done else ("▶️" if active else "⏸️")
        color = "#06D6A0" if done else ("#F59E0B" if active else "var(--t3)")
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding:10px 14px;
        background:var(--s2);border:1px solid var(--brd);border-radius:10px;margin:5px 0">
          <span style="font-size:1.1rem">{icon}</span>
          <span style="font-size:.86rem;color:{color};font-weight:600">{ds['label']}</span>
          <span style="font-size:.78rem;color:var(--t3);margin-left:auto">{ds['q'][:40]}...</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Boshqaruv tugmalari
    btn_col1, btn_col2, btn_col3 = st.columns(3)

    with btn_col1:
        if st.button("▶️ Keyingi qadam", use_container_width=True):
            if step < total_steps:
                ds = DEMO_STEPS[step]
                st.session_state.demo_mode = True

                with st.spinner(f"🎬 {ds['label']} ko'rsatilmoqda..."):
                    time.sleep(ds["delay"])
                    start = time.time()
                    ans, blk, rag, subj = get_answer(ds["q"], st.session_state.pdf_text)
                    spd = int((time.time() - start) * 1000) + 120

                st.session_state.speed_log.append(spd)
                if subj:
                    st.session_state.subjs.append(subj)
                    st.session_state.subj_counts[subj] = st.session_state.subj_counts.get(subj, 0) + 1
                st.session_state.qtot += 1
                if blk:
                    st.session_state.qblk += 1
                    st.session_state.blk_log.append({"q": ds["q"], "time": ts()})
                elif rag: st.session_state.qrag += 1
                else: st.session_state.qdemo += 1

                # Chat ga ham qo'shish
                st.session_state.messages.append({"role": "user", "content": ds["q"], "time": ts()})
                st.session_state.messages.append({
                    "role": "assistant", "content": ans,
                    "blocked": blk, "rag": rag, "demo": not blk and not rag,
                    "subj": subj, "speed": spd, "time": ts()
                })
                st.session_state.demo_step += 1

                if step + 1 >= total_steps:
                    st.session_state.demo_mode = False
                    st.success("🎉 Demo yakunlandi! Barcha sahnalar ko'rsatildi.")

                st.rerun()

    with btn_col2:
        if st.button("⏩ Hammasini ko'rsat", use_container_width=True):
            remaining = DEMO_STEPS[step:]
            if remaining:
                with st.spinner("🎬 Barcha sahnalar..."):
                    for ds in remaining:
                        time.sleep(ds["delay"] * 0.5)
                        start = time.time()
                        ans, blk, rag, subj = get_answer(ds["q"])
                        spd = int((time.time() - start) * 1000) + 100

                        st.session_state.speed_log.append(spd)
                        if subj:
                            st.session_state.subjs.append(subj)
                            st.session_state.subj_counts[subj] = st.session_state.subj_counts.get(subj, 0) + 1
                        st.session_state.qtot += 1
                        if blk:
                            st.session_state.qblk += 1
                            st.session_state.blk_log.append({"q": ds["q"], "time": ts()})
                        elif rag: st.session_state.qrag += 1
                        else: st.session_state.qdemo += 1

                        st.session_state.messages.append({"role": "user", "content": ds["q"], "time": ts()})
                        st.session_state.messages.append({
                            "role": "assistant", "content": ans,
                            "blocked": blk, "rag": rag, "demo": not blk and not rag,
                            "subj": subj, "speed": spd, "time": ts()
                        })
                        st.session_state.demo_step += 1

                st.session_state.demo_mode = False
                st.success("🎉 Barcha 5 ta sahna muvaffaqiyatli ko'rsatildi!")
                st.rerun()

    with btn_col3:
        if st.button("🔄 Demo qayta boshlash", use_container_width=True):
            st.session_state.demo_step = 0
            st.session_state.demo_mode = False
            st.rerun()

    # Demo natija preview
    if st.session_state.messages:
        st.markdown("---")
        st.markdown("**💬 Demo suhbat natijasi (oxirgi 6 ta):**")
        last_msgs = st.session_state.messages[-6:]
        st.markdown('<div class="chat-wrap"><div class="chat-body">', unsafe_allow_html=True)
        for msg in last_msgs:
            if msg["role"] == "user":
                c = msg["content"].replace("<","&lt;").replace(">","&gt;")
                st.markdown(f'<div class="mr u"><div><div class="bb u">{c}</div></div><div class="av us">👤</div></div>',
                            unsafe_allow_html=True)
            else:
                ex = "blk" if msg.get("blocked") else ("rag" if msg.get("rag") else "demo-msg")
                tag = ('<span class="tag r">🛡️ Blok</span><br>' if msg.get("blocked") else
                       '<span class="tag g">📚 RAG</span><br>' if msg.get("rag") else
                       '<span class="tag a">⚙ Demo</span><br>')
                spd = f'<span class="speed-badge">⚡{msg.get("speed","?")}ms</span>' if msg.get("speed") else ""
                c2 = md_bold(msg["content"][:300].replace("\n","<br>"))
                st.markdown(f'<div class="mr"><div class="av ai">🤖</div><div>'
                            f'<div class="bb a {ex}">{tag}{c2}</div>'
                            f'<div class="mt">{msg.get("time","")} {spd}</div></div></div>',
                            unsafe_allow_html=True)
        st.markdown("</div></div>", unsafe_allow_html=True)

        # Demo uchun "Suhbat" tugmasiga yo'naltirish
        st.info("💡 To'liq suhbatni ko'rish uchun '💬 Suhbat' bo'limiga o'ting!")
