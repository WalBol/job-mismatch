"""Kerja Mismatch — Malaysia's skills mismatch, in data.

Run: streamlit run streamlit_app.py
"""
from __future__ import annotations

import math

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app import queries
from app.bootstrap import ensure_db

st.set_page_config(
    page_title="Kerja Mismatch",
    page_icon="🇲🇾",
    layout="wide",
    initial_sidebar_state="expanded",
)
ensure_db()

TEAL = "#0F766E"
TEAL_DARK = "#115E59"
TEAL_LIGHT = "#CCFBF1"
AMBER = "#D97706"
RED = "#B91C1C"
INK = "#0F172A"
MUTED = "#64748B"
LINE = "#E2E8F0"

PAGES = ["overview", "mismatch", "qualifications", "occupations", "states", "personal", "about"]

LABELS = {
    "en": {
        "overview": "Overview",
        "mismatch": "Underemployment",
        "qualifications": "Qualifications & pay",
        "occupations": "Occupations",
        "states": "States",
        "personal": "Check my salary",
        "about": "About",
    },
    "ms": {
        "overview": "Ringkasan",
        "mismatch": "Bawah guna",
        "qualifications": "Kelulusan & gaji",
        "occupations": "Pekerjaan",
        "states": "Negeri",
        "personal": "Semak gaji saya",
        "about": "Tentang",
    },
}

AGE = {
    "overall": ("All ages", "Semua umur"),
    "15-24": ("15–24", "15–24"),
    "25-34": ("25–34", "25–34"),
    "35-44": ("35–44", "35–44"),
    "45+": ("45+", "45+"),
}
EDU = {
    "overall": ("All education levels", "Semua tahap pendidikan"),
    "none": ("No formal education", "Tiada pendidikan formal"),
    "primary": ("Primary", "Primari"),
    "secondary": ("Secondary", "Sekunder"),
    "tertiary": ("Tertiary", "Tertier"),
}
CERT = {
    "overall": ("All certificates", "Semua sijil"),
    "none": ("None", "Tiada"),
    "spm": ("SPM", "SPM"),
    "stpm": ("STPM", "STPM"),
    "diploma": ("Diploma", "Diploma"),
    "degree": ("Degree", "Ijazah"),
}
OCC = {
    "overall": ("All occupations", "Semua pekerjaan"),
    "managers": ("Managers", "Pengurus"),
    "professionals": ("Professionals", "Profesional"),
    "technicians": ("Technicians", "Teknisi"),
    "clerical": ("Clerical", "Kerani"),
    "service_sales": ("Service & sales", "Perkhidmatan & jualan"),
    "agriculture": ("Agriculture", "Pertanian"),
    "craft": ("Craft & trades", "Kraf & pertukangan"),
    "operators": ("Plant operators", "Pengendali mesin"),
    "elementary": ("Elementary", "Asas"),
}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@500;600&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
    h1, h2, h3, h4 { font-family: 'Poppins', system-ui, sans-serif !important; letter-spacing: -.015em; }
    [data-testid="stMetricValue"] { font-family: 'Poppins', system-ui, sans-serif; font-size: 1.65rem; }
    [data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #E2E8F0; }
    .block-container { padding-top: 2.2rem; max-width: 1180px; }
    .km-eyebrow { color:#0F766E; font-size:.75rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; margin-bottom:.35rem; }
    .km-note { background:#F0FDFA; border-left:4px solid #0F766E; padding:.8rem 1rem; border-radius:0 8px 8px 0; font-size:.9rem; color:#134E4A; }
    .km-warn { background:#FFFBEB; border-left-color:#D97706; color:#78350F; }
    .km-big { font-family:'Poppins',sans-serif; font-size:2.1rem; font-weight:600; line-height:1.15; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "page" not in st.session_state:
    st.session_state.page = "overview"


def T(en: str, ms: str) -> str:
    return ms if st.session_state.lang == "ms" else en


def lbl(mapping: dict, key: str) -> str:
    pair = mapping.get(key)
    if not pair:
        return str(key)
    return pair[1] if st.session_state.lang == "ms" else pair[0]


def money(value, decimals: int = 0) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "-"
    return f"RM {float(value):,.{decimals}f}"


def pct(value, decimals: int = 1) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "-"
    return f"{float(value):.{decimals}f}%"


def quarter(value) -> str:
    try:
        year, month = str(value)[:7].split("-")
        q = (int(month) - 1) // 3 + 1
        return f"Q{q} {year}"
    except (ValueError, IndexError):
        return str(value)[:7]


def year(value) -> str:
    try:
        return str(value)[:4]
    except Exception:  # noqa: BLE001
        return str(value)


@st.cache_data(show_spinner=False)
def get_summary() -> dict:
    return queries.summary()


@st.cache_data(show_spinner=False)
def get_sru_age():
    return queries.sru_age()


@st.cache_data(show_spinner=False)
def get_sru_sex():
    return queries.sru_sex()


@st.cache_data(show_spinner=False)
def get_youth():
    return queries.youth()


@st.cache_data(show_spinner=False)
def get_education():
    return queries.wages_education()


@st.cache_data(show_spinner=False)
def get_certificate():
    return queries.wages_certificate()


@st.cache_data(show_spinner=False)
def get_occupation():
    return queries.wages_occupation()


@st.cache_data(show_spinner=False)
def get_state_wages():
    return queries.wages_state()


@st.cache_data(show_spinner=False)
def get_percentiles():
    return queries.percentiles()


@st.cache_data(show_spinner=False)
def get_cpi():
    return queries.cpi_state()


@st.cache_data(show_spinner=False)
def get_lfs_state():
    return queries.lfs_state()


@st.cache_data(show_spinner=False)
def get_opr():
    return queries.opr_series()


s = get_summary()


def chart_base(fig: go.Figure, height: int = 320, y_title: str = "") -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        yaxis_title=y_title,
    )
    fig.update_yaxes(gridcolor="#F1F5F9")
    fig.update_xaxes(showgrid=False)
    return fig


# ------------------------------- sidebar -------------------------------

with st.sidebar:
    st.markdown("## Kerja Mismatch")
    st.caption(T("Malaysia's skills mismatch, in data", "Ketidakpadanan kemahiran Malaysia, dalam data"))

    lang_choice = st.radio(
        "Language / Bahasa",
        ["English", "Bahasa Melayu"],
        index=0 if st.session_state.lang == "en" else 1,
        horizontal=True,
        key="lang_radio",
    )
    st.session_state.lang = "en" if lang_choice == "English" else "ms"

    st.divider()
    st.caption(T("Page", "Halaman"))
    for key in PAGES:
        if st.button(
            LABELS[st.session_state.lang][key],
            key=f"nav_{key}",
            width="stretch",
            type="primary" if st.session_state.page == key else "secondary",
        ):
            st.session_state.page = key
            st.rerun()

    st.divider()
    if s["sru"]:
        st.metric(T("Mismatch risk", "Risiko bawah guna"), pct(s["sru"]["value"]), help=quarter(s["sru"]["date"]))
    st.caption(T("Source: DOSM · BNM", "Sumber: DOSM · BNM"))


# -------------------------------- pages --------------------------------


def page_overview() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('The problem', 'Masalahnya')}</div>", unsafe_allow_html=True)
    st.title(T("Malaysia is working — but not at its skill level", "Malaysia bekerja — tetapi bukan pada tahap kemahirannya"))
    st.write(
        T(
            "Skills-related underemployment measures tertiary-educated workers in semi-skilled or low-skilled jobs. "
            "It is not unemployment: people have work, but the work does not use their qualifications — and pay stays low.",
            "Bawah guna berkaitan kemahiran mengukur pekerja berpendidikan tertier yang bekerja dalam pekerjaan separa mahir "
            "atau rendah kemahiran. Ia bukan pengangguran: mereka bekerja, tetapi kerja itu tidak menggunakan kelulusan — dan gaji kekal rendah.",
        )
    )

    cols = st.columns(4)
    cards = [
        (T("Mismatch rate", "Kadar bawah guna"), pct(s["sru"]["value"]) if s["sru"] else "-", quarter(s["sru"]["date"]) if s["sru"] else ""),
        (T("People affected", "Individu terjejas"), f"{s['persons']['value'] / 1000:.2f}m" if s["persons"] else "-", quarter(s["persons"]["date"]) if s["persons"] else ""),
        (T("Youth mismatch", "Bawah guna belia"), pct(s["youth_sru"]["value"]) if s["youth_sru"] else "-", T("ages 15–24", "umur 15–24")),
        (T("Median wage", "Gaji median"), money(s["wage"]["median"]) if s["wage"] else "-", year(s["wage"]["date"]) if s["wage"] else ""),
    ]
    for col, (label, value, foot) in zip(cols, cards):
        with col:
            st.metric(label, value, help=foot)
            st.caption(foot)

    extra1, extra2, extra3 = st.columns(3)
    with extra1:
        st.metric(T("Youth unemployment", "Pengangguran belia"), pct(s["youth"]["u_rate_15_24"]) if s["youth"] else "-", help=T("ages 15–24", "umur 15–24"))
    with extra2:
        st.metric(T("Tertiary median wage", "Gaji median tertier"), money(s["tertiary"]["median"]) if s["tertiary"] else "-", help=year(s["tertiary"]["date"]) if s["tertiary"] else "")
    with extra3:
        st.metric(T("OPR", "OPR"), f"{s['opr']['rate']:.2f}%" if s["opr"] else "-", help=T("policy rate", "kadar dasar"))

    rates, persons = get_sru_age()
    rates["date"] = pd.to_datetime(rates["date"])
    fig = go.Figure()
    for age_key, color, width in [("overall", TEAL, 3), ("15-24", AMBER, 2), ("25-34", "#0EA5E9", 2)]:
        if age_key in rates:
            fig.add_trace(
                go.Scatter(
                    x=rates["date"],
                    y=rates[age_key],
                    name=lbl(AGE, age_key),
                    line=dict(color=color, width=width),
                )
            )
    chart_base(fig, 340, T("Rate (%)", "Kadar (%)"))
    st.plotly_chart(fig, width="stretch")
    st.caption(T("Share of employed tertiary-educated workers in semi-skilled or low-skilled jobs.", "Peratus pekerja tertier yang bekerja dalam pekerjaan separa mahir atau rendah kemahiran."))

    st.divider()
    left, right = st.columns([1.2, 0.8])
    with left:
        st.subheader(T("Who is affected?", "Siapa terjejas?"))
        persons["date"] = pd.to_datetime(persons["date"])
        fig = go.Figure()
        for age_key, color in [("15-24", "#F59E0B"), ("25-34", "#0EA5E9"), ("35-44", "#14B8A6"), ("45+", "#64748B")]:
            if age_key in persons:
                fig.add_trace(
                    go.Scatter(
                        x=persons["date"], y=persons[age_key], name=lbl(AGE, age_key),
                        stackgroup="one", line=dict(width=0.5, color=color),
                    )
                )
        chart_base(fig, 300, T("Persons ('000)", "Individu ('000)"))
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader(T("Latest snapshot", "Ringkasan terkini"))
        latest = rates.iloc[-1]
        rows = []
        for key in ["overall", "15-24", "25-34", "35-44", "45+"]:
            if key in latest:
                per = persons[persons["date"] == latest["date"]]
                rows.append(
                    {
                        T("Age group", "Kumpulan umur"): lbl(AGE, key),
                        T("Rate", "Kadar"): f"{latest[key]:.1f}%",
                        T("Persons ('000)", "Individu ('000)"): f"{per[key].iloc[0]:,.0f}" if not per.empty and key in per else "-",
                    }
                )
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    st.markdown(
        f"<div class='km-note'><strong>{T('Key point', 'Perkara utama')}:</strong> "
        f"{T('One in three tertiary-educated workers is in a job below their qualification. For workers aged 15–24, it is nearly two in three.', 'Satu daripada tiga pekerja tertier bekerja di bawah kelulusan mereka. Bagi pekerja berumur 15–24, hampir dua daripada tiga.')}</div>",
        unsafe_allow_html=True,
    )


def page_mismatch() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('Underemployment', 'Bawah guna')}</div>", unsafe_allow_html=True)
    st.title(T("The mismatch, by age and sex", "Ketidakpadanan, mengikut umur dan jantina"))
    st.write(
        T(
            "Younger workers carry the highest mismatch. The rate falls with age, but the number of affected workers peaks in the 25–34 group — prime working age.",
            "Pekerja muda menanggung ketidakpadanan tertinggi. Kadar menurun dengan umur, tetapi bilangan pekerja terjejas memuncak pada kumpulan 25–34 — usia bekerja utama.",
        )
    )

    rates, persons = get_sru_age()
    rates["date"] = pd.to_datetime(rates["date"])
    persons["date"] = pd.to_datetime(persons["date"])

    fig = go.Figure()
    for key, color in [("15-24", "#F59E0B"), ("25-34", "#0EA5E9"), ("35-44", "#14B8A6"), ("45+", "#64748B")]:
        if key in rates:
            fig.add_trace(go.Scatter(x=rates["date"], y=rates[key], name=lbl(AGE, key), line=dict(color=color, width=2)))
    chart_base(fig, 360, T("Rate (%)", "Kadar (%)"))
    st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)
    with left:
        st.subheader(T("Affected persons", "Individu terjejas"))
        fig = go.Figure()
        for key, color in [("15-24", "#F59E0B"), ("25-34", "#0EA5E9"), ("35-44", "#14B8A6"), ("45+", "#64748B")]:
            if key in persons:
                fig.add_trace(go.Scatter(x=persons["date"], y=persons[key], name=lbl(AGE, key), line=dict(color=color, width=2)))
        chart_base(fig, 300, T("Persons ('000)", "Individu ('000)"))
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader(T("By sex", "Mengikut jantina"))
        sex = get_sru_sex()
        sex["date"] = pd.to_datetime(sex["date"])
        fig = go.Figure()
        names = {"male": T("Male", "Lelaki"), "female": T("Female", "Perempuan"), "overall": T("Overall", "Keseluruhan")}
        for key, color in [("male", TEAL), ("female", AMBER)]:
            if key in sex:
                fig.add_trace(go.Scatter(x=sex["date"], y=sex[key], name=names[key], line=dict(color=color, width=2)))
        chart_base(fig, 300, T("Rate (%)", "Kadar (%)"))
        st.plotly_chart(fig, width="stretch")

    st.divider()
    st.subheader(T("Youth unemployment", "Pengangguran belia"))
    y = get_youth()
    y["date"] = pd.to_datetime(y["date"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=y["date"], y=y["u_rate_15_24"], name=T("Ages 15–24", "Umur 15–24"), line=dict(color=RED, width=2)))
    fig.add_trace(go.Scatter(x=y["date"], y=y["u_rate_15_30"], name=T("Ages 15–30", "Umur 15–30"), line=dict(color=AMBER, width=2)))
    chart_base(fig, 300, T("Unemployment rate (%)", "Kadar pengangguran (%)"))
    st.plotly_chart(fig, width="stretch")
    st.caption(T("Underemployment is not the same as unemployment: youth unemployment is about 10%, while youth underemployment is above 60%.", "Bawah guna bukan sama dengan pengangguran: pengangguran belia sekitar 10%, manakala bawah guna belia melebihi 60%."))


def page_qualifications() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('Qualifications', 'Kelulusan')}</div>", unsafe_allow_html=True)
    st.title(T("Does education still pay?", "Adakah pendidikan masih berbaloi?"))
    st.write(
        T(
            "A tertiary qualification still carries a wage premium — but the premium is modest, and many graduates work in jobs that do not require it.",
            "Kelulusan tertier masih membawa premium gaji — tetapi premiumnya sederhana, dan ramai graduan bekerja dalam pekerjaan yang tidak memerlukannya.",
        )
    )

    edu = get_education()
    latest_date = edu["date"].max()
    latest = edu[(edu["date"] == latest_date) & (edu["education"] != "overall")].copy()
    latest["label"] = latest["education"].map(lambda x: lbl(EDU, x))

    cols = st.columns(4)
    overall = edu[(edu["date"] == latest_date) & (edu["education"] == "overall")]["median"]
    tertiary = latest[latest["education"] == "tertiary"]["median"]
    secondary = latest[latest["education"] == "secondary"]["median"]
    if not tertiary.empty and not secondary.empty:
        premium = float(tertiary.iloc[0]) - float(secondary.iloc[0])
        premium_pct = premium / float(secondary.iloc[0]) * 100
        cards = [
            (T("Median wage", "Gaji median"), money(overall.iloc[0]) if not overall.empty else "-"),
            (T("Tertiary median", "Median tertier"), money(tertiary.iloc[0])),
            (T("Tertiary vs secondary", "Tertier vs sekunder"), f"+{money(premium)}"),
            (T("Wage premium", "Premium gaji"), f"+{premium_pct:.0f}%"),
        ]
        for col, (label, value) in zip(cols, cards):
            with col:
                st.metric(label, value)

    st.divider()
    left, right = st.columns([1, 1])
    with left:
        st.subheader(T(f"Median wage by education ({year(latest_date)})", f"Gaji median mengikut pendidikan ({year(latest_date)})"))
        fig = px.bar(
            latest.sort_values("median"),
            x="median",
            y="label",
            orientation="h",
            color_discrete_sequence=[TEAL],
            labels={"median": T("Median wage (RM)", "Gaji median (RM)"), "label": ""},
        )
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
        fig.update_xaxes(tickprefix="RM ", gridcolor="#F1F5F9")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader(T("Certificate matters too", "Sijil juga penting"))
        cert = get_certificate()
        cert_latest = cert[(cert["date"] == cert["date"].max()) & (cert["certificate"].isin(["spm", "stpm", "diploma", "degree"]))].copy()
        cert_latest["label"] = cert_latest["certificate"].map(lambda x: lbl(CERT, x))
        fig = px.bar(
            cert_latest.sort_values("median"),
            x="median",
            y="label",
            orientation="h",
            color_discrete_sequence=["#0EA5E9"],
            labels={"median": T("Median wage (RM)", "Gaji median (RM)"), "label": ""},
        )
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
        fig.update_xaxes(tickprefix="RM ", gridcolor="#F1F5F9")
        st.plotly_chart(fig, width="stretch")

    st.divider()
    st.subheader(T("Median wage over time", "Gaji median dari semasa ke semasa"))
    trend = edu[edu["education"].isin(["secondary", "tertiary"])].copy()
    trend["label"] = trend["education"].map(lambda x: lbl(EDU, x))
    fig = px.line(
        trend,
        x="date",
        y="median",
        color="label",
        color_discrete_sequence=[TEAL, AMBER],
        labels={"date": "", "median": T("Median wage (RM)", "Gaji median (RM)"), "label": ""},
    )
    chart_base(fig, 320, T("Median wage (RM)", "Gaji median (RM)"))
    st.plotly_chart(fig, width="stretch")
    st.caption(T("Nominal wages, annual data. Not adjusted for inflation.", "Gaji nominal, data tahunan. Tidak diselaraskan dengan inflasi."))


def page_occupations() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('Occupations', 'Pekerjaan')}</div>", unsafe_allow_html=True)
    st.title(T("Where the low pay is", "Di mana gaji rendah"))
    st.write(
        T(
            "Elementary, agricultural and service jobs pay the least. These are also the jobs that absorb many qualified workers.",
            "Pekerjaan asas, pertanian dan perkhidmatan membayar paling rendah. Pekerjaan inilah yang menyerap ramai pekerja berkelulusan.",
        )
    )

    occ = get_occupation()
    latest_date = occ["date"].max()
    latest = occ[(occ["date"] == latest_date) & (occ["occupation"] != "overall")].copy()
    latest["label"] = latest["occupation"].map(lambda x: lbl(OCC, x))
    latest = latest.sort_values("median")

    colors = []
    for key in latest["occupation"]:
        colors.append({"managers": TEAL_DARK, "professionals": TEAL, "technicians": "#0EA5E9"}.get(key, AMBER))

    fig = go.Figure(
        go.Bar(
            x=latest["median"],
            y=latest["label"],
            orientation="h",
            marker_color=colors,
            text=[f"RM {v:,.0f}" for v in latest["median"]],
            textposition="outside",
            hovertemplate="%{y}<br>Median RM%{x:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(height=420, margin=dict(l=10, r=40, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
    fig.update_xaxes(tickprefix="RM ", gridcolor="#F1F5F9")
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width="stretch")

    left, right = st.columns([0.9, 1.1])
    with left:
        st.subheader(T("Latest detail", "Butiran terkini"))
        table = latest[["label", "recipients", "median", "mean"]].rename(
            columns={
                "label": T("Occupation", "Pekerjaan"),
                "recipients": T("Recipients ('000)", "Penerima ('000)"),
                "median": T("Median", "Median"),
                "mean": T("Mean", "Purata"),
            }
        )
        st.dataframe(
            table.sort_values(T("Median", "Median"), ascending=False),
            hide_index=True,
            width="stretch",
            column_config={
                T("Median", "Median"): st.column_config.NumberColumn(format="RM %.0f"),
                T("Mean", "Purata"): st.column_config.NumberColumn(format="RM %.0f"),
            },
        )
    with right:
        st.subheader(T("Trend by occupation", "Trend mengikut pekerjaan"))
        options = {lbl(OCC, k): k for k in OCC if k != "overall"}
        chosen_label = st.selectbox(T("Choose an occupation", "Pilih pekerjaan"), list(options))
        chosen = options[chosen_label]
        series = occ[occ["occupation"] == chosen].sort_values("date")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=series["date"], y=series["median"], name=T("Median", "Median"), line=dict(color=TEAL, width=2)))
        fig.add_trace(go.Scatter(x=series["date"], y=series["mean"], name=T("Mean", "Purata"), line=dict(color=AMBER, width=1.8, dash="dot")))
        chart_base(fig, 300, T("Wage (RM)", "Gaji (RM)"))
        st.plotly_chart(fig, width="stretch")

    st.markdown(
        f"<div class='km-note'><strong>{T('Reality check', 'Semakan realiti')}:</strong> "
        f"{T('Elementary occupations have a median wage of about RM1,758 — 40% below the national median of RM2,940.', 'Pekerjaan asas mempunyai gaji median sekitar RM1,758 — 40% di bawah median kebangsaan RM2,940.')}</div>",
        unsafe_allow_html=True,
    )


def page_states() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('Geography', 'Geografi')}</div>", unsafe_allow_html=True)
    st.title(T("Wages and work, state by state", "Gaji dan pekerjaan, negeri demi negeri"))
    st.write(
        T(
            "Wages differ sharply across states. Adjusting for local prices narrows — but does not close — the gap.",
            "Gaji berbeza dengan ketara antara negeri. Pelarasan harga tempatan mengurangkan — tetapi tidak menutup — jurang itu.",
        )
    )

    wages = get_state_wages()
    latest_date = wages["date"].max()
    latest = wages[(wages["date"] == latest_date) & (wages["state"] != "Malaysia")].copy()

    cpi = get_cpi()
    cpi_latest = cpi[cpi["date"] == cpi["date"].max()][["state", "index"]].rename(columns={"index": "cpi"})
    latest = latest.merge(cpi_latest, on="state", how="left")
    latest["real"] = latest["median"] / (latest["cpi"] / 100)

    left, right = st.columns(2)
    with left:
        st.subheader(T(f"Median wage ({year(latest_date)})", f"Gaji median ({year(latest_date)})"))
        data = latest.sort_values("median")
        fig = px.bar(
            data, x="median", y="state", orientation="h", color_discrete_sequence=[TEAL],
            labels={"median": T("Median wage (RM)", "Gaji median (RM)"), "state": ""},
        )
        fig.update_layout(height=460, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
        fig.update_xaxes(tickprefix="RM ", gridcolor="#F1F5F9")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader(T("Real wage (2010 prices)", "Gaji sebenar (harga 2010)"))
        data = latest.dropna(subset=["real"]).sort_values("real")
        fig = px.bar(
            data, x="real", y="state", orientation="h", color_discrete_sequence=["#0EA5E9"],
            labels={"real": T("Real median wage (RM)", "Gaji median sebenar (RM)"), "state": ""},
        )
        fig.update_layout(height=460, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
        fig.update_xaxes(tickprefix="RM ", gridcolor="#F1F5F9")
        st.plotly_chart(fig, width="stretch")

    st.divider()
    st.subheader(T("Unemployment by state", "Pengangguran mengikut negeri"))
    lfs = get_lfs_state()
    lfs_latest = lfs[lfs["date"] == lfs["date"].max()].sort_values("u_rate")
    fig = px.bar(
        lfs_latest, x="u_rate", y="state", orientation="h", color_discrete_sequence=[AMBER],
        labels={"u_rate": T("Unemployment rate (%)", "Kadar pengangguran (%)"), "state": ""},
    )
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white")
    fig.update_xaxes(ticksuffix="%", gridcolor="#F1F5F9")
    st.plotly_chart(fig, width="stretch")
    st.caption(
        T(
            "Notes: state wages are annual 2025, nominal; CPI is the latest state index (2010=100). "
            "State unemployment is all ages, not youth-specific.",
            "Nota: gaji negeri adalah tahunan 2025, nominal; CPI ialah indeks negeri terkini (2010=100). "
            "Pengangguran negeri merangkumi semua umur, bukan belia sahaja.",
        )
    )


def _percentile(salary: float, points: list[tuple[int, float]]) -> float:
    if salary <= points[0][1]:
        return max(1.0, points[0][0] * salary / points[0][1])
    if salary >= points[-1][1]:
        span = points[-1][1] - points[-2][1]
        extra = (salary - points[-1][1]) / span * 10 if span else 9
        return min(99.0, points[-1][0] + extra)
    for (p1, v1), (p2, v2) in zip(points, points[1:]):
        if v1 <= salary <= v2:
            return p1 + (salary - v1) / (v2 - v1) * (p2 - p1)
    return 50.0


def page_personal() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('Personal check', 'Semakan peribadi')}</div>", unsafe_allow_html=True)
    st.title(T("Where does your salary sit?", "Di manakah kedudukan gaji anda?"))
    st.write(
        T(
            "Compare your monthly salary with the national formal wage distribution, your occupation and your state. "
            "This is a benchmark, not a verdict.",
            "Bandingkan gaji bulanan anda dengan taburan gaji formal kebangsaan, pekerjaan dan negeri anda. "
            "Ini penanda aras, bukan penghakiman.",
        )
    )

    perc = get_percentiles()
    if perc.empty:
        st.error(T("No wage percentile data.", "Tiada data persentil gaji."))
        return
    row = perc.sort_values("date").iloc[-1]
    points = [(p, float(row[f"p{p}"])) for p in [10, 20, 30, 40, 50, 60, 70, 80, 90]]

    wages = get_state_wages()
    state_latest = wages[(wages["date"] == wages["date"].max()) & (wages["state"] != "Malaysia")]
    states = sorted(state_latest["state"].unique())

    occ = get_occupation()
    occ_latest = occ[(occ["date"] == occ["date"].max()) & (occ["occupation"] != "overall")]
    occ_map = dict(zip(occ_latest["occupation"], occ_latest["median"]))

    rates, _ = get_sru_age()
    rate_row = rates.iloc[-1]

    age_keys = ["15-24", "25-34", "35-44", "45+"]
    age_options = {lbl(AGE, k): k for k in age_keys}
    edu_keys = ["tertiary", "secondary", "primary", "none"]
    edu_options = {lbl(EDU, k): k for k in edu_keys}
    occ_keys = [k for k in OCC if k != "overall"]
    occ_options = {lbl(OCC, k): k for k in occ_keys}

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        age_label = st.selectbox(T("Age group", "Kumpulan umur"), list(age_options), index=1)
        age_key = age_options[age_label]
    with col2:
        edu_label = st.selectbox(T("Education", "Pendidikan"), list(edu_options), index=0)
        edu_key = edu_options[edu_label]
    with col3:
        state_key = st.selectbox(T("State", "Negeri"), states, index=states.index("Selangor") if "Selangor" in states else 0)
    with col4:
        salary = st.number_input(T("Monthly salary (RM)", "Gaji bulanan (RM)"), 0, 100000, 3000, step=100)

    occ_label = st.selectbox(T("Occupation", "Pekerjaan"), list(occ_options), index=4)
    occ_key = occ_options[occ_label]

    percentile = _percentile(float(salary), points)
    state_median = float(state_latest[state_latest["state"] == state_key]["median"].iloc[0])
    occ_median = float(occ_map.get(occ_key, 0))
    sru_rate = float(rate_row.get(age_key, 0) or 0)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(T("Percentile", "Persentil"), f"p{percentile:.0f}")
    m2.metric(T("vs state", "vs negeri"), f"{salary / state_median * 100:.0f}%" if state_median else "-", help=money(state_median))
    m3.metric(T("vs occupation", "vs pekerjaan"), f"{salary / occ_median * 100:.0f}%" if occ_median else "-", help=money(occ_median))
    m4.metric(T("Mismatch risk", "Risiko bawah guna"), pct(sru_rate), help=lbl(AGE, age_key))

    if edu_key == "tertiary":
        if sru_rate >= 50:
            risk, cls = T("High mismatch risk", "Risiko ketidakpadanan tinggi"), "km-warn"
        elif sru_rate >= 30:
            risk, cls = T("Moderate mismatch risk", "Risiko ketidakpadanan sederhana"), "km-warn"
        else:
            risk, cls = T("Lower mismatch risk", "Risiko ketidakpadanan lebih rendah"), ""
        message = T(
            f"About {sru_rate:.1f}% of tertiary-educated workers in your age group are in semi-skilled or low-skilled jobs.",
            f"Kira-kira {sru_rate:.1f}% pekerja tertier dalam kumpulan umur anda bekerja dalam pekerjaan separa mahir atau rendah kemahiran.",
        )
    else:
        risk, cls = T("Not applicable", "Tidak berkenaan"), ""
        message = T(
            "Skills-related underemployment measures tertiary-educated workers. Your wage percentile is still shown above.",
            "Bawah guna berkaitan kemahiran mengukur pekerja berpendidikan tertier. Persentil gaji anda masih dipaparkan di atas.",
        )
    st.markdown(f"<div class='km-note {cls}'><strong>{risk}.</strong> {message}</div>", unsafe_allow_html=True)

    st.divider()
    st.subheader(T("Your position in the national wage distribution", "Kedudukan anda dalam taburan gaji kebangsaan"))
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[p for p, _ in points],
            y=[v for _, v in points],
            mode="lines+markers",
            name=T("Formal wage percentiles", "Persentil gaji formal"),
            line=dict(color=TEAL, width=2),
            marker=dict(size=7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[percentile],
            y=[salary],
            mode="markers",
            name=T("Your salary", "Gaji anda"),
            marker=dict(color=RED, size=14, symbol="diamond"),
        )
    )
    fig.add_annotation(x=percentile, y=salary, text=T("You", "Anda"), showarrow=True, arrowhead=2, ay=-30)
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      xaxis_title=T("Percentile", "Persentil"), yaxis_title=T("Monthly wage (RM)", "Gaji bulanan (RM)"),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_yaxes(tickprefix="RM ", gridcolor="#F1F5F9")
    fig.update_xaxes(ticksuffix="th", gridcolor="#F1F5F9")
    st.plotly_chart(fig, width="stretch")

    st.caption(
        T(
            "Benchmarks: national formal wage percentiles (DOSM), state median wage (2025) and occupation median (2025). "
            "Percentile is interpolated from published p10–p90 and is indicative only.",
            "Penanda aras: persentil gaji formal kebangsaan (DOSM), gaji median negeri (2025) dan median pekerjaan (2025). "
            "Persentil diinterpolasi daripada p10–p90 yang diterbitkan dan bersifat indikatif sahaja.",
        )
    )


def page_about() -> None:
    st.markdown(f"<div class='km-eyebrow'>{T('About', 'Tentang')}</div>", unsafe_allow_html=True)
    st.title(T("How this is measured", "Bagaimana ini diukur"))
    st.write(
        T(
            "Kerja Mismatch is an open-data project about skills-related underemployment in Malaysia: people with tertiary "
            "education working in jobs that do not use their qualifications.",
            "Kerja Mismatch ialah projek data terbuka tentang bawah guna berkaitan kemahiran di Malaysia: individu berpendidikan "
            "tertier yang bekerja dalam pekerjaan yang tidak menggunakan kelulusan mereka.",
        )
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader(T("Definitions", "Definisi"))
        st.markdown(
            f"""
- **{T('Skills-related underemployment (SRU)', 'Bawah guna berkaitan kemahiran (SRU)')}**: {T('tertiary-educated workers in semi-skilled or low-skilled jobs.', 'pekerja berpendidikan tertier dalam pekerjaan separa mahir atau rendah kemahiran.')}
- **{T('Rate', 'Kadar')}**: {T('share of employed tertiary-educated workers who are underemployed.', 'peratus pekerja tertier yang bekerja tetapi bawah guna.')}
- **{T('Persons', 'Individu')}**: {T("number of workers ('000).", "bilangan pekerja ('000).")}
- **{T('Real wage', 'Gaji sebenar')}**: {T('nominal wage divided by the state CPI index (2010 = 100).', 'gaji nominal dibahagi indeks CPI negeri (2010 = 100).')}
            """
        )
    with col2:
        st.subheader(T("Data sources", "Sumber data"))
        st.markdown(
            """
- [DOSM OpenDOSM](https://open.dosm.gov.my) — SRU, labour force, wages, CPI, population
- [BNM](https://data.bnm.gov.my) — OPR
- [data.gov.my](https://data.gov.my) — open data API
            """
        )

    st.subheader(T("Caveats", "Had"))
    st.markdown(
        f"""
- {T('SRU is published nationally, not by state or district.', 'SRU diterbitkan secara kebangsaan, bukan mengikut negeri atau daerah.')}
- {T('Wage data is annual and nominal; CPI is monthly and state-level.', 'Data gaji adalah tahunan dan nominal; CPI adalah bulanan dan peringkat negeri.')}
- {T('Occupation categories follow the national classification and are broad.', 'Kategori pekerjaan mengikut klasifikasi kebangsaan dan bersifat luas.')}
- {T('The personal check is a benchmark, not financial or career advice.', 'Semakan peribadi ialah penanda aras, bukan nasihat kewangan atau kerjaya.')}
- {T('Underemployment is not the same as unemployment or gig work.', 'Bawah guna bukan sama dengan pengangguran atau kerja gig.')}
        """
    )

    st.subheader(T("Data status", "Status data"))
    st.dataframe(
        pd.DataFrame(
            {
                T("Item", "Perkara"): [
                    T("Underemployment", "Bawah guna"),
                    T("Wages", "Gaji"),
                    T("Formal wage percentiles", "Persentil gaji formal"),
                    T("CPI", "CPI"),
                    T("OPR", "OPR"),
                ],
                T("Latest", "Terkini"): [
                    quarter(s["sru"]["date"]) if s["sru"] else "-",
                    year(s["wage"]["date"]) if s["wage"] else "-",
                    quarter(s["meta"].get("percentile_latest", "")),
                    s["meta"].get("cpi_latest", "-"),
                    s["opr"]["date"] if s["opr"] else "-",
                ],
            }
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(T("Independent project for education and research. Not an official government website.", "Projek bebas untuk pendidikan dan penyelidikan. Bukan laman rasmi kerajaan."))


PAGES_FN = {
    "overview": page_overview,
    "mismatch": page_mismatch,
    "qualifications": page_qualifications,
    "occupations": page_occupations,
    "states": page_states,
    "personal": page_personal,
    "about": page_about,
}

PAGES_FN[st.session_state.page]()
