import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
st.set_page_config(page_title="BuildFlow ERP | Qurilish Portfoliosi", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
    .stApp { background: radial-gradient(circle at top right, #111827, #070b14); color: #f8fafc; }
    [data-testid="stSidebar"] { background: #0d1322; border-right: 1px solid rgba(56, 189, 248, 0.15); }
    .hero-banner {
        background: linear-gradient(125deg, #0f172a 0%, #1e3a8a 45%, #0284c7 100%);
        padding: 26px 32px; border-radius: 18px; margin-bottom: 24px;
        box-shadow: 0 12px 32px -4px rgba(2, 132, 199, 0.35);
        border: 1px solid rgba(125, 211, 252, 0.25);
    }
    .hero-title { font-size: 26px; font-weight: 800; color: #ffffff; letter-spacing: -0.02em; margin: 0; }
    .hero-sub { font-size: 14px; color: #e0f2fe; margin-top: 6px; font-weight: 500; }
    .kpi-card {
        background: linear-gradient(160deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.95));
        backdrop-filter: blur(10px);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 16px; padding: 18px 20px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
        transition: all 0.25s ease;
    }
    .kpi-card:hover { transform: translateY(-4px); border-color: #38bdf8; box-shadow: 0 12px 24px rgba(56, 189, 248, 0.2); }
    .kpi-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: #94a3b8; font-weight: 700; }
    .kpi-value { font-size: 24px; font-weight: 800; color: #ffffff; margin-top: 6px; }
    .kpi-delta { font-size: 12px; color: #34d399; margin-top: 4px; font-weight: 600; }
    .styled-table {
        width: 100%; border-collapse: separate; border-spacing: 0;
        background: #0f172a; border-radius: 14px; overflow: hidden;
        border: 1px solid #1e293b; box-shadow: 0 6px 18px rgba(0,0,0,0.3);
        margin-bottom: 16px; font-size: 13.5px;
    }
    .styled-table th {
        background: linear-gradient(90deg, #1e293b, #0f172a);
        color: #93c5fd; font-weight: 700; text-transform: uppercase; font-size: 11.5px;
        letter-spacing: 0.05em; padding: 13px 15px; text-align: left; border-bottom: 1px solid #334155;
    }
    .styled-table td {
        padding: 12px 15px; color: #e2e8f0; border-bottom: 1px solid rgba(51, 65, 85, 0.5);
    }
    .styled-table tr:hover td { background-color: rgba(56, 189, 248, 0.07); }
    .styled-table tr:last-child td { border-bottom: none; }
    .st-pill {
        padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; display: inline-block;
    }
    .st-ok { background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }
    .st-warn { background: rgba(245, 158, 11, 0.18); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }
    .st-err { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
    .st-info { background: rgba(59, 130, 246, 0.18); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4); }
    .pbar-bg { width: 100%; background: #1e293b; border-radius: 999px; height: 8px; overflow: hidden; margin-top: 4px; }
    .pbar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #3b82f6, #10b981); }
    .kanban-header {
        font-size: 13.5px; font-weight: 800; padding: 10px 14px; border-radius: 10px;
        margin-bottom: 14px; text-align: center; color: white; letter-spacing: 0.04em;
        box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    }
    .k-card {
        background: linear-gradient(145deg, #1e293b, #111827);
        border: 1px solid #334155; border-left: 4px solid #3b82f6; border-radius: 12px;
        padding: 14px; margin-bottom: 12px; box-shadow: 0 6px 14px rgba(0,0,0,0.25);
    }
    .login-box {
        background: linear-gradient(145deg, #1e293b, #0f172a);
        padding: 24px 28px; border-radius: 18px; border: 1px solid rgba(56, 189, 248, 0.25);
        box-shadow: 0 20px 45px rgba(0,0,0,0.55);
    }
    .role-pill {
        background: rgba(30, 41, 59, 0.7); border: 1px solid #334155; padding: 11px 15px;
        border-radius: 12px; margin-bottom: 9px; font-size: 13px; transition: 0.2s;
    }
    .role-pill:hover { border-color: #38bdf8; background: rgba(30, 41, 59, 1); }
</style>
""", unsafe_allow_html=True)
def get_conn():
    return sqlite3.connect("qurilish.db", check_same_thread=False)
def calc_construction_materials(maydon, xonalar, qavatlar):
    f_area = maydon / qavatlar
    w_m = round(np.sqrt(f_area * 1.65), 1)
    h_m = round(f_area / w_m, 1)
    perimetr = 2 * (w_m + h_m)
    poydevor_uzunlik = perimetr + (xonalar / qavatlar) * 3.5
    beton_m3 = round(poydevor_uzunlik * 0.4 * 0.8 + (qavatlar - 1) * f_area * 0.16, 1)
    armatura_kg = round(beton_m3 * 85.0, 0)
    tashqi_devor_m2 = perimetr * 3.0 * qavatlar
    ichki_devor_m2 = xonalar * 11.5
    gisht_dona = round(tashqi_devor_m2 * 102 + ichki_devor_m2 * 52, 0)
    sement_qop = round((gisht_dona / 1000.0) * 6.5 + (tashqi_devor_m2 + ichki_devor_m2) * 0.35, 0)
    eshik_dona = int(xonalar + qavatlar * 3)
    deraza_dona = int(xonalar + 2 * qavatlar)
    tom_m2 = round(f_area * 1.25, 1)
    yogoch_m3 = round(tom_m2 * 0.045, 2)
    elektr_rozetka_m = round(maydon * 3.6 + xonalar * 14, 0)
    elektr_kuch_m = round(maydon * 1.4 + qavatlar * 18, 0)
    suv_quvur_m = round(w_m * 2.4 + qavatlar * 18, 0)
    kanalizatsiya_m = round(w_m * 1.9 + qavatlar * 14, 0)
    return {
        "w_m": w_m, "h_m": h_m,
        "beton_m3": beton_m3,
        "armatura_kg": armatura_kg,
        "gisht_dona": gisht_dona,
        "sement_qop": sement_qop,
        "eshik_dona": eshik_dona,
        "deraza_dona": deraza_dona,
        "tom_m2": tom_m2,
        "yogoch_m3": yogoch_m3,
        "elektr_m": elektr_rozetka_m,
        "elektr_kuch_m": elektr_kuch_m,
        "suv_m": suv_quvur_m,
        "santex_m": kanalizatsiya_m
    }
def seed_data(c):
    c.execute("DELETE FROM users")
    c.execute("DELETE FROM projects")
    c.execute("DELETE FROM bim_items")
    c.execute("DELETE FROM task_schedule")
    c.execute("DELETE FROM material_stock")
    c.execute("DELETE FROM kanban_cards")
    users_data = [
        ("muhandis", "123", "Loyihachi-muhandis", "Karimov Azamat", "Bosh BIM Muhandis"),
        ("menejer", "123", "Loyiha menejeri", "Valiyev Bobur", "Loyiha Menejeri (PM)"),
        ("hisobchi", "123", "Hisobchi-smetachi", "Toshmatova Dilnoza", "Bosh Smetachi-Hisobchi"),
        ("prorab", "123", "Prorab va ustalar", "Aliyev Sardor", "Uchastka Prorabi"),
        ("buyurtmachi", "123", "Buyurtmachi", "Xonadon Egasi", "Buyurtmachi")
    ]
    c.executemany("INSERT INTO users VALUES (?,?,?,?,?)", users_data)
    m = calc_construction_materials(150.0, 9, 2)
    c.execute("INSERT INTO projects VALUES (?,?,?,?,?,?,?,?,?)",
              ("PRJ-01", f"2 qavatli turar-joy ({m['w_m']} x {m['h_m']} m, 9 xona)", "Samarqand sh., Universitet xiyoboni", 150.0, "Xonadon Egasi", "2026-12-01", "2027-01-25", 9, 2))
    bim_data = [
        ("BIM-01", "Pishgan g'isht (250x120x65 mm)", f"{int(m['w_m']*1000)}x{int(m['h_m']*1000)} mm", m["gisht_dona"], "dona", 0),
        ("BIM-02", "Tayyor beton M300 (Poydevor/Seysmo)", "B22.5", m["beton_m3"], "m³", 0),
        ("BIM-03", "Armatura A500C (D12-D16 mm)", "11.7 m", m["armatura_kg"], "kg", 0),
        ("BIM-04", "Sement M400 (G'isht va suvoq)", "50 kg", m["sement_qop"], "qop", 0),
        ("BIM-05", "Kirish va ichki xona eshiklari", "2100x900 mm", m["eshik_dona"], "dona", 0),
        ("BIM-06", "Plastik derazalar (Akfa 2 qavatli)", "1500x1400 mm", m["deraza_dona"], "dona", 0),
        ("BIM-07", "Tom yopish: Profnastil (0.45 mm)", "1150 mm", m["tom_m2"], "m²", 0),
        ("BIM-08", "Tom yog'och stropila va reykalar", "50x150 mm", m["yogoch_m3"], "m³", 0),
        ("BIM-09", "Elektr kabel VVGng-LS 3x2.5 (Xonalar)", "3x2.5 mm²", m["elektr_m"], "metr", 1),
        ("BIM-10", "Elektr kuch kabeli VVGng-LS 3x4 (Oshxona/Sanuzel)", "3x4.0 mm²", m["elektr_kuch_m"], "metr", 0),
        ("BIM-11", "Issiq va sovuq suv quvuri PPR D25", "D25 mm", m["suv_m"], "metr", 0),
        ("BIM-12", "Kanalizatsiya quvuri PVX D110 / D50", "D110 mm", m["santex_m"], "metr", 1)
    ]
    c.executemany("INSERT INTO bim_items VALUES (?,?,?,?,?,?)", bim_data)
    tasks_data = [
        ("1. Arxitektura loyihasi va smeta tasdig'i", "2026-12-01", 4, 100, 1, "Muhandislar"),
        ("2. Kotlovan, armatura to'qish va beton quyish", "2026-12-05", 8, 100, 1, "1-brigada"),
        ("3. Tashqi va ichki g'isht devorlarni terish", "2026-12-13", 12, 75, 1, "2-brigada"),
        ("4. Tom stropila o'rnatish va profnastil yopish", "2026-12-25", 7, 30, 1, "Tom ustalari"),
        ("5. Deraza va eshik romlarini o'rnatish", "2027-01-01", 5, 0, 1, "2-brigada"),
        ("6. Elektr simlari va suv-kanalizatsiya quvurlari", "2027-01-04", 7, 0, 0, "Elektriklar"),
        ("7. Sement suvoq va ichki pardozlash ishlari", "2027-01-11", 10, 0, 1, "3-brigada"),
        ("8. Sinov, tozalash va uyni topshirish", "2027-01-21", 4, 0, 1, "Komissiya")
    ]
    c.executemany("INSERT INTO task_schedule (nomi, boshlanish, davomiylik, bajarildi, kritik, resurs) VALUES (?,?,?,?,?,?)", tasks_data)
    stock_data = [
        ("MAT-01", "Pishgan g'isht (250x120x65)", "dona", m["gisht_dona"], m["gisht_dona"], round(m["gisht_dona"]*0.75, 0), 1350),
        ("MAT-02", "Tayyor beton M300", "m³", m["beton_m3"], m["beton_m3"], m["beton_m3"], 780000),
        ("MAT-03", "Armatura A500C (D12-D16)", "kg", m["armatura_kg"], m["armatura_kg"], m["armatura_kg"], 9200),
        ("MAT-04", "Sement M400 (50 kg qop)", "qop", m["sement_qop"], round(m["sement_qop"]*0.8, 0), round(m["sement_qop"]*0.65, 0), 43000),
        ("MAT-05", "Eshiklar (MDF va kirish temir)", "dona", m["eshik_dona"], m["eshik_dona"], 1, 1650000),
        ("MAT-06", "Plastik derazalar (Akfa)", "dona", m["deraza_dona"], m["deraza_dona"], 0, 1450000),
        ("MAT-07", "Tom profnastili (0.45 mm)", "m²", m["tom_m2"], m["tom_m2"], round(m["tom_m2"]*0.3, 1), 68000),
        ("MAT-08", "Tom yog'och taxta/brus", "m³", m["yogoch_m3"], m["yogoch_m3"], round(m["yogoch_m3"]*0.5, 2), 3400000),
        ("MAT-09", "Elektr kabel VVGng 3x2.5", "metr", m["elektr_m"], m["elektr_m"], 140, 14000),
        ("MAT-10", "Elektr kuch kabeli VVGng 3x4", "metr", m["elektr_kuch_m"], m["elektr_kuch_m"], 45, 22000),
        ("MAT-11", "Suv quvuri PPR D25 mm", "metr", m["suv_m"], m["suv_m"], 25, 16000),
        ("MAT-12", "Kanalizatsiya quvuri PVX D110", "metr", m["santex_m"], m["santex_m"], 18, 38000)
    ]
    c.executemany("INSERT INTO material_stock VALUES (?,?,?,?,?,?,?)", stock_data)
    kanban_data = [
        ("Tom yog'och stropila karkasini yig'ish", "Tom ustalari", "Bajarilmoqda", "2026-12-28", "Brus 50x150 o'rnatilmoqda", None),
        ("Akfa deraza va eshiklarni o'rnatish", "2-brigada", "Rejada", "2027-01-03", "Ombordan olib chiqiladi", None),
        ("Asosiy devorlar g'isht terish ishlari", "2-brigada", "Tekshiruvda", "2026-12-24", "Prorab tekshiruvi kutilmoqda", None),
        ("Poydevor beton va armatura ishlari", "1-brigada", "Tayyor", "2026-12-12", "Beton M300 mustahkamligi tekshirildi", None)
    ]
    c.executemany("INSERT INTO kanban_cards (sarlavha, brigada, holat, dedlayn, izoh, foto) VALUES (?,?,?,?,?,?)", kanban_data)
def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT, full_name TEXT, lavozim TEXT)")
    cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
    if "lavozim" not in cols:
        c.execute("DROP TABLE users")
        c.execute("CREATE TABLE users (username TEXT PRIMARY KEY, password TEXT, role TEXT, full_name TEXT, lavozim TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS projects (obyekt_id TEXT PRIMARY KEY, nomi TEXT, manzili TEXT, maydoni REAL, buyurtmachi TEXT, boshlanish TEXT, tugash TEXT, xonalar INTEGER, qavatlar INTEGER)")
    p_cols = [r[1] for r in c.execute("PRAGMA table_info(projects)").fetchall()]
    if "xonalar" not in p_cols:
        c.execute("DROP TABLE projects")
        c.execute("CREATE TABLE projects (obyekt_id TEXT PRIMARY KEY, nomi TEXT, manzili TEXT, maydoni REAL, buyurtmachi TEXT, boshlanish TEXT, tugash TEXT, xonalar INTEGER, qavatlar INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS bim_items (element_kod TEXT PRIMARY KEY, turi TEXT, olcham TEXT, hajm REAL, birlik TEXT, kolliziya INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS task_schedule (bosqich_id INTEGER PRIMARY KEY AUTOINCREMENT, nomi TEXT, boshlanish TEXT, davomiylik INTEGER, bajarildi INTEGER, kritik INTEGER, resurs TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS material_stock (material_id TEXT PRIMARY KEY, nomi TEXT, birlik TEXT, reja_hajm REAL, kirim_hajm REAL, sarf_hajm REAL, narx REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS kanban_cards (karta_id INTEGER PRIMARY KEY AUTOINCREMENT, sarlavha TEXT, brigada TEXT, holat TEXT, dedlayn TEXT, izoh TEXT, foto BLOB)")
    c.execute("SELECT COUNT(*) FROM projects")
    if c.fetchone()[0] == 0:
        seed_data(c)
    else:
        c.execute("SELECT COUNT(*) FROM bim_items")
        if c.fetchone()[0] < 12:
            seed_data(c)
    conn.commit()
    conn.close()
init_db()
if "user" not in st.session_state:
    st.session_state.user = None
def kpi_box(label, value, delta, color="#3b82f6"):
    st.markdown(f"""
    <div class="kpi-card" style="border-top: 3px solid {color};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-delta">{delta}</div>
    </div>
    """, unsafe_allow_html=True)
def html_table(headers, rows_html):
    th_str = "".join([f"<th>{h}</th>" for h in headers])
    st.markdown(f"""
    <table class="styled-table">
        <thead><tr>{th_str}</tr></thead>
        <tbody>{rows_html}</tbody>
    </table>
    """, unsafe_allow_html=True)
def draw_door_arc(fig, hx, hy, radius, start_deg, end_deg, bg_color="#f1f5f9"):
    theta = np.linspace(np.radians(start_deg), np.radians(end_deg), 18)
    xs = hx + radius * np.cos(theta)
    ys = hy + radius * np.sin(theta)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#475569", width=1.4, dash="dot"), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[hx, xs[-1]], y=[hy, ys[-1]], mode="lines", line=dict(color="#0f172a", width=2.8), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[hx, xs[0]], y=[hy, ys[0]], mode="lines", line=dict(color=bg_color, width=4.4), showlegend=False, hoverinfo="skip"))
def draw_window_segment(fig, x0, y0, x1, y1):
    fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", line=dict(color="#0284c7", width=7.5), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", line=dict(color="#ffffff", width=2.5), showlegend=False, hoverinfo="skip"))
def generate_dynamic_floorplan(total_area, total_rooms, total_floors, floor_num, kolliziya_soni, show_mep=True):
    fig = go.Figure()
    floor_area = total_area / total_floors
    W = round(np.sqrt(floor_area * 1.65), 2)
    H = round(floor_area / W, 2)
    x_left = round(W * 0.35, 2)
    x_right = round(W * 0.66, 2)
    y_top_wall = round(H * 0.56, 2)
    fig.add_trace(go.Scatter(
        x=[x_left, x_right, x_right, x_left, x_left],
        y=[0, 0, y_top_wall, y_top_wall, 0],
        fill="toself", fillcolor="rgba(241, 245, 249, 0.96)",
        mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
    ))
    hall_area = round((x_right - x_left) * y_top_wall, 1)
    hall_title = "DAXLIZ (KIRISH)<br>VA MARKAZIY XOLL" if floor_num == 1 else f"{floor_num}-QAVAT MARKAZIY<br>XOLL"
    fig.add_annotation(x=(x_left + x_right) / 2, y=y_top_wall * 0.48,
                       text=f"<b>{hall_title}<br>{hall_area} m²</b>",
                       showarrow=False, font=dict(color="#0f172a", size=10.5))
    stair_h = round(min(1.42, y_top_wall * 0.32), 2) if total_floors > 1 else 0.0
    avail_right_h = round(y_top_wall - stair_h, 2)
    if floor_num == 1:
        y_mid_left = round(y_top_wall * 0.42, 2)
        s_left_area = round(x_left * y_mid_left, 1)
        fig.add_trace(go.Scatter(
            x=[0, x_left, x_left, 0, 0], y=[0, 0, y_mid_left, y_mid_left, 0],
            fill="toself", fillcolor="rgba(254, 226, 226, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=x_left / 2, y=y_mid_left / 2,
                           text=f"<b>SANUZEL<br>{s_left_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=9.8))
        draw_window_segment(fig, 0, round(y_mid_left * 0.28, 2), 0, round(y_mid_left * 0.72, 2))
        drs1 = min(0.7, y_mid_left * 0.5)
        dys1 = round((y_mid_left - drs1) / 2, 2)
        draw_door_arc(fig, x_left, dys1, drs1, 90, 180, bg_color="#fee2e2")
        top_left_h = round(H - y_mid_left, 2)
        ens_w = round(x_left * 0.42, 2)
        ens_h = round(top_left_h * 0.38, 2)
        ens_y0 = round(H - ens_h, 2)
        bed_area = round(x_left * top_left_h - ens_w * ens_h, 1)
        ens_area = round(ens_w * ens_h, 1)
        fig.add_trace(go.Scatter(
            x=[0, x_left, x_left, 0, 0], y=[y_mid_left, y_mid_left, H, H, y_mid_left],
            fill="toself", fillcolor="rgba(219, 234, 254, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(ens_w + x_left) / 2, y=y_mid_left + top_left_h * 0.42,
                           text=f"<b>OTA-ONA<br>YOTOQXONASI<br>{bed_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=9.2))
        fig.add_trace(go.Scatter(
            x=[0, ens_w, ens_w, 0, 0], y=[ens_y0, ens_y0, H, H, ens_y0],
            fill="toself", fillcolor="rgba(254, 226, 226, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=2.4), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=ens_w / 2, y=(ens_y0 + H) / 2,
                           text=f"<b>SANUZEL<br>{ens_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=7.8))
        draw_door_arc(fig, ens_w, round(ens_y0 + ens_h * 0.2, 2), round(min(0.55, ens_h * 0.55), 2), 0, 90, bg_color="#dbeafe")
        draw_window_segment(fig, 0, round(y_mid_left + (ens_y0 - y_mid_left) * 0.2, 2), 0, round(ens_y0 - 0.2, 2))
        dr2 = min(0.75, (y_top_wall - y_mid_left) * 0.55)
        dy2 = round(y_mid_left + (y_top_wall - y_mid_left - dr2) / 2, 2)
        draw_door_arc(fig, x_left, dy2, dr2, 90, 180, bg_color="#dbeafe")
        k_area = round((W - x_right) * avail_right_h, 1)
        fig.add_trace(go.Scatter(
            x=[x_right, W, W, x_right, x_right], y=[0, 0, avail_right_h, avail_right_h, 0],
            fill="toself", fillcolor="rgba(209, 250, 229, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(x_right + W) / 2, y=avail_right_h / 2,
                           text=f"<b>OSHXONA<br>{k_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=10))
        draw_window_segment(fig, W, round(avail_right_h * 0.28, 2), W, round(avail_right_h * 0.72, 2))
        drk = min(0.75, avail_right_h * 0.45)
        dyk = round((avail_right_h - drk) / 2, 2)
        draw_door_arc(fig, x_right, dyk, drk, 0, 90, bg_color="#d1fae5")
        m_area = round((W - x_left) * (H - y_top_wall), 1)
        fig.add_trace(go.Scatter(
            x=[x_left, W, W, x_left, x_left], y=[y_top_wall, y_top_wall, H, H, y_top_wall],
            fill="toself", fillcolor="rgba(254, 243, 199, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(x_left + W) / 2, y=(y_top_wall + H) / 2,
                           text=f"<b>MEHMONXONA<br>{m_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=10.5))
        draw_window_segment(fig, round(x_left + (W - x_left) * 0.35, 2), H, round(x_left + (W - x_left) * 0.65, 2), H)
        drm = min(0.85, (x_right - x_left) * 0.35)
        dxm = round((x_left + x_right - drm) / 2, 2)
        draw_door_arc(fig, dxm, y_top_wall, drm, 0, 90, bg_color="#fef3c7")
    else:
        y_mid_left_f2 = round(y_top_wall * 0.62, 2)
        b1_area = round(x_left * y_mid_left_f2, 1)
        fig.add_trace(go.Scatter(
            x=[0, x_left, x_left, 0, 0], y=[0, 0, y_mid_left_f2, y_mid_left_f2, 0],
            fill="toself", fillcolor="rgba(204, 251, 241, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=x_left / 2, y=y_mid_left_f2 / 2,
                           text=f"<b>BOLALAR<br>YOTOQXONASI<br>{b1_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=9.8))
        draw_window_segment(fig, 0, round(y_mid_left_f2 * 0.25, 2), 0, round(y_mid_left_f2 * 0.75, 2))
        dr1 = min(0.75, y_mid_left_f2 * 0.42)
        dy1 = round((y_mid_left_f2 - dr1) / 2, 2)
        draw_door_arc(fig, x_left, dy1, dr1, 90, 180, bg_color="#ccfbf1")
        b2_area = round(x_left * (H - y_mid_left_f2), 1)
        fig.add_trace(go.Scatter(
            x=[0, x_left, x_left, 0, 0], y=[y_mid_left_f2, y_mid_left_f2, H, H, y_mid_left_f2],
            fill="toself", fillcolor="rgba(224, 231, 255, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=x_left / 2, y=(y_mid_left_f2 + H) / 2,
                           text=f"<b>YOTOQXONA<br>{b2_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=9.6))
        draw_window_segment(fig, 0, round(y_mid_left_f2 + (H - y_mid_left_f2) * 0.3, 2), 0, round(y_mid_left_f2 + (H - y_mid_left_f2) * 0.7, 2))
        dr2 = min(0.72, (y_top_wall - y_mid_left_f2) * 0.55)
        dy2 = round(y_mid_left_f2 + (y_top_wall - y_mid_left_f2 - dr2) / 2, 2)
        draw_door_arc(fig, x_left, dy2, dr2, 90, 180, bg_color="#e0e7ff")
        s_area = round((W - x_right) * avail_right_h, 1)
        fig.add_trace(go.Scatter(
            x=[x_right, W, W, x_right, x_right], y=[0, 0, avail_right_h, avail_right_h, 0],
            fill="toself", fillcolor="rgba(254, 226, 226, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(x_right + W) / 2, y=avail_right_h / 2,
                           text=f"<b>SANUZEL<br>{s_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=10))
        draw_window_segment(fig, W, round(avail_right_h * 0.32, 2), W, round(avail_right_h * 0.68, 2))
        drs = min(0.75, avail_right_h * 0.45)
        dys = round((avail_right_h - drs) / 2, 2)
        draw_door_arc(fig, x_right, dys, drs, 0, 90, bg_color="#fee2e2")
        sub_x = round(x_right + (W - x_right) * 0.48, 2)
        sub_y_mid = round((y_top_wall + H) / 2, 2)
        main_bed_area = round((sub_x - x_left) * (H - y_top_wall), 1)
        ward_area = round((W - sub_x) * (sub_y_mid - y_top_wall), 1)
        ens2_area = round((W - sub_x) * (H - sub_y_mid), 1)
        fig.add_trace(go.Scatter(
            x=[x_left, sub_x, sub_x, x_left, x_left], y=[y_top_wall, y_top_wall, H, H, y_top_wall],
            fill="toself", fillcolor="rgba(219, 234, 254, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=3), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(x_left + sub_x) / 2, y=(y_top_wall + H) / 2,
                           text=f"<b>YOTOQXONA<br>(GARDEROBLI)<br>{main_bed_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=9.8))
        draw_window_segment(fig, round(x_left + (sub_x - x_left) * 0.3, 2), H, round(x_left + (sub_x - x_left) * 0.7, 2), H)
        drm = min(0.8, (x_right - x_left) * 0.32)
        dxm = round((x_left + x_right - drm) / 2, 2)
        draw_door_arc(fig, dxm, y_top_wall, drm, 0, 90, bg_color="#dbeafe")
        fig.add_trace(go.Scatter(
            x=[sub_x, W, W, sub_x, sub_x], y=[y_top_wall, y_top_wall, sub_y_mid, sub_y_mid, y_top_wall],
            fill="toself", fillcolor="rgba(243, 232, 255, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=2.5), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(sub_x + W) / 2, y=(y_top_wall + sub_y_mid) / 2,
                           text=f"<b>GARDEROB<br>{ward_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=8.4))
        drw = min(0.6, (sub_y_mid - y_top_wall) * 0.52)
        dyw = round(y_top_wall + (sub_y_mid - y_top_wall - drw) / 2, 2)
        draw_door_arc(fig, sub_x, dyw, drw, 0, 90, bg_color="#f3e8ff")
        fig.add_trace(go.Scatter(
            x=[sub_x, W, W, sub_x, sub_x], y=[sub_y_mid, sub_y_mid, H, H, sub_y_mid],
            fill="toself", fillcolor="rgba(254, 226, 226, 0.96)",
            mode="lines", line=dict(color="#1e293b", width=2.5), showlegend=False, hoverinfo="skip"
        ))
        fig.add_annotation(x=(sub_x + W) / 2, y=(sub_y_mid + H) / 2,
                           text=f"<b>SANUZEL<br>{ens2_area} m²</b>",
                           showarrow=False, font=dict(color="#0f172a", size=8.4))
        dre = min(0.6, (H - sub_y_mid) * 0.52)
        dye = round(sub_y_mid + (H - sub_y_mid - dre) / 2, 2)
        draw_door_arc(fig, sub_x, dye, dre, 0, 90, bg_color="#fee2e2")
    if total_floors > 1:
        sy0 = round(avail_right_h, 2)
        sy1 = round(y_top_wall, 2)
        sy_mid = round((sy0 + sy1) / 2, 2)
        land_w = round((W - x_right) * 0.24, 2)
        st_end_x = round(W - land_w, 2)
        fig.add_trace(go.Scatter(
            x=[x_right, W, W, x_right, x_right], y=[sy0, sy0, sy1, sy1, sy0],
            fill="toself", fillcolor="#cbd5e1",
            mode="lines", line=dict(color="#1e293b", width=2.5), showlegend=False, hoverinfo="skip"
        ))
        fig.add_trace(go.Scatter(x=[x_right, st_end_x], y=[sy_mid, sy_mid], mode="lines", line=dict(color="#0f172a", width=2.2), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[st_end_x, st_end_x], y=[sy0, sy1], mode="lines", line=dict(color="#475569", width=1.6), showlegend=False, hoverinfo="skip"))
        for sx_s in np.linspace(x_right, st_end_x, 7)[1:-1]:
            fig.add_trace(go.Scatter(x=[sx_s, sx_s], y=[sy0, sy_mid], mode="lines", line=dict(color="#334155", width=1.3), showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=[sx_s, sx_s], y=[sy_mid, sy1], mode="lines", line=dict(color="#334155", width=1.3), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[x_right, x_right], y=[sy0 + 0.08, sy1 - 0.08], mode="lines", line=dict(color="#cbd5e1", width=4.5), showlegend=False, hoverinfo="skip"))
        fig.add_annotation(x=(x_right + st_end_x) / 2, y=(sy0 + sy_mid) / 2, text="<b>1-QATOR →</b>", showarrow=False, font=dict(color="#0f172a", size=7.8))
        fig.add_annotation(x=(x_right + st_end_x) / 2, y=(sy_mid + sy1) / 2, text="<b>← 2-QATOR</b>", showarrow=False, font=dict(color="#0f172a", size=7.8))
    t = 0.22
    fig.add_trace(go.Scatter(
        x=[-t, W + t, W + t, -t, -t], y=[-t, -t, H + t, H + t, -t],
        mode="lines", line=dict(color="#0f172a", width=6.5), showlegend=False, hoverinfo="skip"
    ))
    if floor_num == 1:
        door_x = round((x_left + x_right) / 2 - 0.45, 2)
        draw_door_arc(fig, door_x, 0, 0.9, 0, 90, bg_color="#f1f5f9")
        sx0, sx1 = round(door_x - 0.4, 2), round(door_x + 1.3, 2)
        sy_bot = -round(H * 0.15, 2)
        fig.add_trace(go.Scatter(
            x=[sx0, sx1, sx1, sx0, sx0], y=[sy_bot, sy_bot, 0, 0, sy_bot],
            fill="toself", fillcolor="#cbd5e1", mode="lines",
            line=dict(color="#0f172a", width=2.5), showlegend=False, hoverinfo="skip"
        ))
        for step in [0.33, 0.66]:
            sy_line = round(sy_bot * step, 2)
            fig.add_trace(go.Scatter(x=[sx0, sx1], y=[sy_line, sy_line], mode="lines", line=dict(color="#334155", width=1.8), showlegend=False, hoverinfo="skip"))
        fig.add_annotation(x=(sx0 + sx1) / 2, y=sy_bot - H * 0.04, text="<b>KIRISH ZINASI</b>", showarrow=False, font=dict(color="#38bdf8", size=10))
    fig.add_annotation(x=W / 2, y=H + (H * 0.08), text=f"◀──────────── {int(W*1000)} mm ({W} m) ────────────▶", showarrow=False, font=dict(color="#e2e8f0", size=11))
    fig.add_annotation(x=-(W * 0.07), y=H / 2, text=f"{int(H*1000)} mm ({H} m)", textangle=-90, showarrow=False, font=dict(color="#e2e8f0", size=11))
    if show_mep:
        if floor_num == 1:
            y_mid_l1 = round(y_top_wall * 0.42, 2)
            ens_x_m = round(x_left * 0.21, 2)
            ens_y_m = round(H - (H - y_mid_l1) * 0.19, 2)
            s_left_x = round(x_left * 0.35, 2)
            s_left_y = round(y_mid_l1 * 0.45, 2)
            k_right_x = round(x_right + (W - x_right) * 0.72, 2)
            k_right_y = round(avail_right_h * 0.45, 2)
            panel_x = round(x_left + 0.28, 2)
            panel_y = round(0.32, 2)
            if kolliziya_soni > 0:
                cx_k = round((x_left + x_right) / 2, 2)
                cy_k = round(y_top_wall * 0.58, 2)
                fig.add_trace(go.Scatter(
                    x=[ens_x_m, s_left_x, cx_k, k_right_x],
                    y=[ens_y_m, s_left_y, cy_k, k_right_y],
                    mode="lines+markers", name="Suv/Kanalizatsiya quvuri",
                    line=dict(color="#059669", width=4.2, dash="dash"),
                    marker=dict(size=7, color="#059669")
                ))
                fig.add_trace(go.Scatter(
                    x=[panel_x, cx_k, round((x_left + W) / 2, 2), None, cx_k, round(x_left * 0.68, 2), None, cx_k, round(x_right + (W - x_right) * 0.35, 2)],
                    y=[panel_y, cy_k, round((y_top_wall + H) / 2, 2), None, cy_k, round(y_mid_l1 + (H - y_mid_l1) * 0.35, 2), None, cy_k, round(avail_right_h * 0.72, 2)],
                    mode="lines", name="Elektr simlari (220V)",
                    line=dict(color="#d97706", width=4, dash="dashdot")
                ))
                fig.add_trace(go.Scatter(
                    x=[cx_k], y=[cy_k], mode="markers+text",
                    text=["  KOLLIZIYA (1-qavat)"], textposition="top right",
                    textfont=dict(color="#dc2626", size=11.5, family="Plus Jakarta Sans"),
                    marker=dict(color="#dc2626", size=20, line=dict(color="white", width=2.5)),
                    name="To'qnashuv nuqtasi"
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=[ens_x_m, s_left_x, s_left_x, round(x_left + 0.25, 2), round(W - 0.25, 2), k_right_x],
                    y=[ens_y_m, s_left_y, round(0.18, 2), round(0.18, 2), round(0.18, 2), k_right_y],
                    mode="lines+markers", name="Suv/Kanalizatsiya (Xavfsiz)",
                    line=dict(color="#059669", width=4.2, dash="dash"),
                    marker=dict(size=7, color="#059669")
                ))
                hub_x = round((x_left + x_right) / 2, 2)
                hub_y = round(y_top_wall * 0.78, 2)
                fig.add_trace(go.Scatter(
                    x=[panel_x, hub_x, round((x_left + W) / 2, 2), None, hub_x, round(x_left * 0.68, 2), None, hub_x, round(x_right + (W - x_right) * 0.35, 2)],
                    y=[panel_y, hub_y, round((y_top_wall + H) / 2, 2), None, hub_y, round(y_mid_l1 + (H - y_mid_l1) * 0.35, 2), None, hub_y, round(avail_right_h * 0.72, 2)],
                    mode="lines", name="Elektr simlari (220V)",
                    line=dict(color="#d97706", width=4, dash="dashdot")
                ))
            fig.add_trace(go.Scatter(
                x=[panel_x], y=[panel_y], mode="markers+text", text=[" ЩР-1"], textposition="middle right",
                textfont=dict(color="#b45309", size=9.5, family="Plus Jakarta Sans"),
                marker=dict(symbol="square", size=12, color="#f59e0b", line=dict(color="#0f172a", width=1.5)),
                name="Elektr shiti (ЩР)"
            ))
        else:
            y_mid_l2 = round(y_top_wall * 0.62, 2)
            sub_x2 = round(x_right + (W - x_right) * 0.48, 2)
            sub_ym2 = round((y_top_wall + H) / 2, 2)
            s2_bot_x = round(x_right + (W - x_right) * 0.72, 2)
            s2_bot_y = round(avail_right_h * 0.45, 2)
            s2_top_x = round((sub_x2 + W) / 2, 2)
            s2_top_y = round((sub_ym2 + H) / 2, 2)
            panel2_x = round(x_left + 0.28, 2)
            panel2_y = round(0.32, 2)
            if kolliziya_soni > 0:
                cx_k2 = round((x_left + x_right) / 2, 2)
                cy_k2 = round(y_top_wall * 0.58, 2)
                fig.add_trace(go.Scatter(
                    x=[s2_bot_x, cx_k2, s2_top_x],
                    y=[s2_bot_y, cy_k2, s2_top_y],
                    mode="lines+markers", name="Suv/Kanalizatsiya quvuri",
                    line=dict(color="#059669", width=4.2, dash="dash"),
                    marker=dict(size=7, color="#059669")
                ))
                fig.add_trace(go.Scatter(
                    x=[panel2_x, cx_k2, round((x_left + sub_x2) / 2, 2), None, cx_k2, round(x_left * 0.5, 2), None, cx_k2, round(x_left * 0.5, 2)],
                    y=[panel2_y, cy_k2, round((y_top_wall + H) / 2, 2), None, cy_k2, round(y_mid_l2 * 0.45, 2), None, cy_k2, round((y_mid_l2 + H) / 2, 2)],
                    mode="lines", name="Elektr simlari (220V)",
                    line=dict(color="#d97706", width=4, dash="dashdot")
                ))
                fig.add_trace(go.Scatter(
                    x=[cx_k2], y=[cy_k2], mode="markers+text",
                    text=[f"  KOLLIZIYA ({floor_num}-qavat)"], textposition="top right",
                    textfont=dict(color="#dc2626", size=11.5, family="Plus Jakarta Sans"),
                    marker=dict(color="#dc2626", size=20, line=dict(color="white", width=2.5)),
                    name="To'qnashuv nuqtasi"
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=[s2_bot_x, round(W - 0.22, 2), round(W - 0.22, 2), s2_top_x],
                    y=[s2_bot_y, s2_bot_y, s2_top_y, s2_top_y],
                    mode="lines+markers", name="Suv/Kanalizatsiya (Xavfsiz)",
                    line=dict(color="#059669", width=4.2, dash="dash"),
                    marker=dict(size=7, color="#059669")
                ))
                hub2_x = round((x_left + x_right) / 2, 2)
                hub2_y = round(y_top_wall * 0.72, 2)
                fig.add_trace(go.Scatter(
                    x=[panel2_x, hub2_x, round((x_left + sub_x2) / 2, 2), None, hub2_x, round(x_left * 0.5, 2), None, hub2_x, round(x_left * 0.5, 2)],
                    y=[panel2_y, hub2_y, round((y_top_wall + H) / 2, 2), None, hub2_y, round(y_mid_l2 * 0.45, 2), None, hub2_y, round((y_mid_l2 + H) / 2, 2)],
                    mode="lines", name="Elektr simlari (220V)",
                    line=dict(color="#d97706", width=4, dash="dashdot")
                ))
            fig.add_trace(go.Scatter(
                x=[panel2_x], y=[panel2_y], mode="markers+text", text=[f" ЩР-{floor_num}"], textposition="middle right",
                textfont=dict(color="#b45309", size=9.5, family="Plus Jakarta Sans"),
                marker=dict(symbol="square", size=12, color="#f59e0b", line=dict(color="#0f172a", width=1.5)),
                name="Elektr shiti (ЩР)"
            ))
    y_min_bound = -round(H * 0.24, 2) if floor_num == 1 else -round(H * 0.08, 2)
    fig.update_layout(
        height=485, margin=dict(l=20, r=15, t=20, b=15),
        plot_bgcolor="#1e293b", paper_bgcolor="#0f172a",
        font=dict(color="#f8fafc"),
        xaxis=dict(range=[-(W * 0.12), W + (W * 0.06)], showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(range=[y_min_bound, H + (H * 0.14)], showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x", scaleratio=1),
        legend=dict(orientation="h", yanchor="bottom", y=-0.06, xanchor="center", x=0.5)
    )
    return fig, W, H
def login_page():
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">BuildFlow ERP — Qurilish Sohasi Dasturlar Portfoliosi</div>
        <div class="hero-sub">CAD/BIM • MS Project • 1C: Qurilish • Trello Kanban — Yagona SDLC Axborot Tizimi</div>
    </div>
    """, unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1.15], gap="large")
    with col1:
        st.markdown("""
        <div class="login-box" style="margin-bottom: 16px;">
            <div style="font-size: 24px; font-weight: 800; color: #ffffff; margin-bottom: 6px;">Tizimga kirish</div>
            <div style="font-size: 13.5px; color: #94a3b8;">Rollarga asoslangan kirish nazorati (RBAC) orqali ishchi muhitni oching</div>
        </div>
        """, unsafe_allow_html=True)
        username = st.text_input("Foydalanuvchi logini", placeholder="Masalan: muhandis")
        password = st.text_input("Parol", type="password", placeholder="•••")
        if st.button("Tizimga kirish", type="primary", use_container_width=True):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT username, role, full_name, lavozim FROM users WHERE username=? AND password=?", (username.strip(), password.strip()))
            res = cur.fetchone()
            conn.close()
            if res:
                st.session_state.user = {"username": res[0], "role": res[1], "full_name": res[2], "lavozim": res[3]}
                st.rerun()
            else:
                st.error("Login yoki parol noto'g'ri!")
    with col2:
        st.subheader("Tizim rollari va kirish kalitlari (Parol: 123)")
        roles_info = [
            ("muhandis", "Loyihachi-muhandis", "Maydon, xona va qavat kiritish: 1 va 2-qavat arxitektura rejasini, elektr simlari va suv quvurlarini generatsiya qilish"),
            ("menejer", "Loyiha menejeri", "MS Project Gantt grafigi, kritik yo'l boshqaruvi va yagona baza nazorati"),
            ("hisobchi", "Hisobchi-smetachi", "1C: Qurilish smeta byudjeti, M-29 ombor hisobi va yangi material qo'shish"),
            ("prorab", "Prorab va ustalar", "Trello Kanban doskasi, brigada nazorati va foto-hisobot yuklash"),
            ("buyurtmachi", "Buyurtmachi", "Uy loyihasi chizmasi va qurilish jarayonini real vaqtda kuzatish paneli")
        ]
        for lg, rl, desc in roles_info:
            st.markdown(f"""
            <div class="role-pill">
                <span class="st-pill st-info">{lg}</span> &nbsp;<b style="color:#f8fafc;">{rl}</b><br>
                <span style="color:#94a3b8; font-size:12px;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)
def render_bim(can_edit=False):
    conn = get_conn()
    prj = pd.read_sql("SELECT * FROM projects", conn).iloc[0]
    bim_df = pd.read_sql("SELECT * FROM bim_items", conn)
    kolliziya_soni = int(bim_df["kolliziya"].sum() > 0)
    gisht_soni = float(bim_df[bim_df["element_kod"] == "BIM-01"]["hajm"].values[0])
    beton_hajm = float(bim_df[bim_df["element_kod"] == "BIM-02"]["hajm"].values[0])
    maydon = float(prj["maydoni"])
    xonalar = int(prj["xonalar"])
    qavatlar = int(prj["qavatlar"])
    floor_area = maydon / qavatlar
    W_calc = round(np.sqrt(floor_area * 1.65), 1)
    H_calc = round(floor_area / W_calc, 1)
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_box("Umumiy Maydon", f"{maydon:.1f} m²", f"O'lcham: {W_calc} x {H_calc} m ({qavatlar} qavat)", "#3b82f6")
    with c2: kpi_box("Pishgan G'isht", f"{gisht_soni:,.0f} dona", f"Beton: {beton_hajm} m³", "#10b981")
    with c3: kpi_box("Trassa Kolliziyasi", f"{kolliziya_soni} ta xato" if kolliziya_soni else "0 ta xato", "Suv va elektr kesishuvi" if kolliziya_soni else "Sim va quvurlar ajratilgan", "#ef4444" if kolliziya_soni else "#10b981")
    with c4: kpi_box("Xonalar Soni", f"{xonalar} ta xona", "Daxliz orqali bog'langan", "#8b5cf6")
    st.write("")
    col1, col2 = st.columns([1.25, 1.1], gap="large")
    with col1:
        head_c1, head_c2 = st.columns([2, 1])
        head_c1.subheader("Uyning Arxitektura Chizmasi")
        show_mep = head_c2.toggle("Muhandislik trassalari", value=True)
        if qavatlar == 1:
            fig, _, _ = generate_dynamic_floorplan(maydon, xonalar, qavatlar, 1, kolliziya_soni, show_mep=show_mep)
            st.plotly_chart(fig, use_container_width=True)
        else:
            qavat_tabs = st.tabs([f"🏢 {q}-qavat chizmasi" for q in range(1, qavatlar + 1)])
            for q_idx, q_tab in enumerate(qavat_tabs, start=1):
                with q_tab:
                    fig, _, _ = generate_dynamic_floorplan(maydon, xonalar, qavatlar, q_idx, kolliziya_soni, show_mep=show_mep)
                    st.plotly_chart(fig, use_container_width=True)
        if kolliziya_soni > 0:
            st.error("DIQQAT: Markaziy xollda suv/kanalizatsiya quvurlari va elektr simlari kesishgan (T1 test ssenariysi).")
            if can_edit and st.button("Kolliziyani bartaraf etish (Trassani chetga surish)", type="primary"):
                conn.execute("UPDATE bim_items SET kolliziya=0")
                conn.commit()
                st.rerun()
        else:
            st.success("Barcha muhandislik trassalari (simlar va quvurlar) tekshirildi: kesishuv bartaraf etilgan.")
            if can_edit and st.button("Kolliziya holatini qayta yoqish (T1 test)"):
                conn.execute("UPDATE bim_items SET kolliziya=1 WHERE element_kod IN ('BIM-09', 'BIM-12')")
                conn.commit()
                st.rerun()
    with col2:
        if can_edit:
            with st.container(border=True):
                st.subheader("Uy parametrlarini kiritish (Generatsiya)")
                st.caption("Maydon, xona va qavatlar sonini kiriting — 1 va 2-qavat chizmasi, elektr simlari, suv-kanalizatsiya trubalari hamda barcha qurilish materiallari avtomatik yangilanadi.")
                p1, p2, p3 = st.columns(3)
                yangi_maydon = p1.number_input("Maydon (m²)", min_value=40.0, max_value=1500.0, value=maydon, step=10.0)
                yangi_xona = p2.number_input("Xonalar soni", min_value=4, max_value=24, value=xonalar, step=1)
                yangi_qavat = p3.number_input("Qavatlar soni", min_value=1, max_value=4, value=qavatlar, step=1)
                if st.button("Chizmani generatsiya qilish va bazani yangilash", type="primary", use_container_width=True):
                    m = calc_construction_materials(yangi_maydon, int(yangi_xona), int(yangi_qavat))
                    yangi_nom = f"{int(yangi_qavat)} qavatli turar-joy ({m['w_m']} x {m['h_m']} m, {int(yangi_xona)} xona)"
                    yangi_kun = max(4, round(m["gisht_dona"] / 2000.0))
                    conn.execute("UPDATE projects SET nomi=?, maydoni=?, xonalar=?, qavatlar=? WHERE obyekt_id='PRJ-01'",
                                 (yangi_nom, yangi_maydon, int(yangi_xona), int(yangi_qavat)))
                    conn.execute("UPDATE bim_items SET olcham=?, hajm=? WHERE element_kod='BIM-01'", (f"{int(m['w_m']*1000)}x{int(m['h_m']*1000)} mm", m["gisht_dona"]))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-02'", (m["beton_m3"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-03'", (m["armatura_kg"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-04'", (m["sement_qop"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-05'", (m["eshik_dona"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-06'", (m["deraza_dona"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-07'", (m["tom_m2"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-08'", (m["yogoch_m3"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-09'", (m["elektr_m"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-10'", (m["elektr_kuch_m"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-11'", (m["suv_m"],))
                    conn.execute("UPDATE bim_items SET hajm=? WHERE element_kod='BIM-12'", (m["santex_m"],))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-01'", (m["gisht_dona"], m["gisht_dona"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-02'", (m["beton_m3"], m["beton_m3"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-03'", (m["armatura_kg"], m["armatura_kg"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-04'", (m["sement_qop"], m["sement_qop"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-05'", (m["eshik_dona"], m["eshik_dona"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-06'", (m["deraza_dona"], m["deraza_dona"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-07'", (m["tom_m2"], m["tom_m2"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-08'", (m["yogoch_m3"], m["yogoch_m3"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-09'", (m["elektr_m"], m["elektr_m"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-10'", (m["elektr_kuch_m"], m["elektr_kuch_m"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-11'", (m["suv_m"], m["suv_m"]))
                    conn.execute("UPDATE material_stock SET reja_hajm=?, kirim_hajm=? WHERE material_id='MAT-12'", (m["santex_m"], m["santex_m"]))
                    conn.execute("UPDATE task_schedule SET davomiylik=? WHERE bosqich_id=3", (yangi_kun,))
                    conn.commit()
                    st.rerun()
        st.subheader("Avtomatik Qurilish Materiallari Spetsifikatsiyasi")
        rows = ""
        for _, r in bim_df.iterrows():
            st_badge = '<span class="st-pill st-err">Kolliziya</span>' if r["kolliziya"] == 1 else '<span class="st-pill st-ok">Tasdiqlangan</span>'
            hajm_fmt = f"{r['hajm']:,.0f}" if r['birlik'] in ['dona', 'kg', 'qop', 'metr'] else f"{r['hajm']}"
            rows += f"<tr><td><b>{r['element_kod']}</b></td><td>{r['turi']}</td><td><b>{hajm_fmt}</b> {r['birlik']}</td><td>{st_badge}</td></tr>"
        html_table(["Kod", "Qurilish materiali / Element", "Kerakli hajm", "Holat"], rows)
    conn.close()
def render_gantt(can_edit=False):
    conn = get_conn()
    tasks_df = pd.read_sql("SELECT * FROM task_schedule", conn)
    tasks_df["start_dt"] = pd.to_datetime(tasks_df["boshlanish"])
    tasks_df["end_dt"] = tasks_df["start_dt"] + pd.to_timedelta(tasks_df["davomiylik"], unit="D")
    tasks_df["Turi"] = tasks_df["kritik"].apply(lambda x: "Kritik yo'l" if x == 1 else "Parallel bosqich")
    umumiy_foiz = int(tasks_df["bajarildi"].mean())
    kritik_soni = int(tasks_df["kritik"].sum())
    yakun_sana = tasks_df["end_dt"].max().strftime("%Y-%m-%d")
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_box("Umumiy Tayyorlik", f"{umumiy_foiz}%", "Obyekt progressi", "#10b981")
    with c2: kpi_box("Jami Bosqichlar", f"{len(tasks_df)} ta", f"{kritik_soni} tasi kritik yo'lda", "#3b82f6")
    with c3: kpi_box("Topshirish Sanasi", yakun_sana, "Dinamik CPM prognozi", "#f59e0b")
    with c4: kpi_box("Faol Brigadalar", "5 ta jamoa", "Resurslar taqsimlangan", "#8b5cf6")
    st.write("")
    fig_gantt = px.timeline(
        tasks_df, x_start="start_dt", x_end="end_dt", y="nomi", color="Turi",
        color_discrete_map={"Kritik yo'l": "#ef4444", "Parallel bosqich": "#3b82f6"},
        hover_data=["davomiylik", "bajarildi", "resurs"]
    )
    fig_gantt.update_yaxes(autorange="reversed")
    fig_gantt.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="#0f172a", paper_bgcolor="#0f172a", font=dict(color="#e2e8f0"))
    st.plotly_chart(fig_gantt, use_container_width=True)
    col1, col2 = st.columns([1.45, 1], gap="large")
    with col1:
        st.subheader("Ish bosqichlari jadvali")
        rows = ""
        for _, r in tasks_df.iterrows():
            kr = '<span class="st-pill st-err">Kritik</span>' if r["kritik"] == 1 else '<span class="st-pill st-info">Parallel</span>'
            pbar = f"""
            <div style="display:flex; align-items:center; gap:8px;">
                <div class="pbar-bg"><div class="pbar-fill" style="width:{r['bajarildi']}%;"></div></div>
                <span style="font-size:12px; font-weight:700;">{r['bajarildi']}%</span>
            </div>"""
            rows += f"<tr><td>{r['nomi']}</td><td>{r['boshlanish']}</td><td><b>{r['davomiylik']} kun</b></td><td>{kr}</td><td style='width:140px;'>{pbar}</td><td>{r['resurs']}</td></tr>"
        html_table(["Ish bosqichi", "Boshlanish", "Muddat", "Turi", "Bajarilish", "Mas'ul"], rows)
    with col2:
        if can_edit:
            with st.container(border=True):
                st.subheader("Kritik yo'l boshqaruvi (T4 test)")
                tanlangan_id = st.selectbox("Bosqichni tanlang", tasks_df["bosqich_id"], format_func=lambda x: tasks_df[tasks_df["bosqich_id"]==x]["nomi"].values[0])
                row = tasks_df[tasks_df["bosqich_id"] == tanlangan_id].iloc[0]
                yangi_foiz = st.slider("Bajarilish foizi (%)", 0, 100, int(row["bajarildi"]))
                kechikish = st.number_input("Muddat o'zgarishi (+ kechikish / - tezlashish, kun)", min_value=-5, max_value=15, value=0)
                if st.button("O'zgarishlarni saqlash", type="primary", use_container_width=True):
                    yangi_dav = max(1, int(row["davomiylik"]) + int(kechikish))
                    conn.execute("UPDATE task_schedule SET bajarildi = ?, davomiylik = ? WHERE bosqich_id = ?", (yangi_foiz, yangi_dav, tanlangan_id))
                    if row["kritik"] == 1 and kechikish != 0:
                        keyingilar = tasks_df[tasks_df["bosqich_id"] > tanlangan_id]
                        for _, r in keyingilar.iterrows():
                            yangi_sana = (pd.to_datetime(r["boshlanish"]) + timedelta(days=int(kechikish))).strftime("%Y-%m-%d")
                            conn.execute("UPDATE task_schedule SET boshlanish = ? WHERE bosqich_id = ?", (yangi_sana, r["bosqich_id"]))
                    conn.commit()
                    st.rerun()
    conn.close()
def render_1c(can_edit=False, hide_prices=False):
    conn = get_conn()
    stock_df = pd.read_sql("SELECT * FROM material_stock", conn)
    stock_df["qoldiq"] = stock_df["kirim_hajm"] - stock_df["sarf_hajm"]
    stock_df["reja_summa"] = stock_df["reja_hajm"] * stock_df["narx"]
    stock_df["haqiqiy_summa"] = stock_df["sarf_hajm"] * stock_df["narx"]
    if hide_prices:
        st.info("Buyurtmachi rejimi: Tijorat siri hisoblangan ichki narxlar yopiq, faqat materiallar harakati ko'rsatilmoqda.")
        rows = ""
        for _, r in stock_df.iterrows():
            st_b = '<span class="st-pill st-err">Tugagan</span>' if r["qoldiq"] <= 0 else ('<span class="st-pill st-warn">Kam qoldi</span>' if r["qoldiq"] < 15 else '<span class="st-pill st-ok">Me\'yorda</span>')
            rows += f"<tr><td><b>{r['material_id']}</b></td><td>{r['nomi']}</td><td>{r['reja_hajm']} {r['birlik']}</td><td>{r['sarf_hajm']} {r['birlik']}</td><td><b>{r['qoldiq']} {r['birlik']}</b></td><td>{st_b}</td></tr>"
        html_table(["Kod", "Material nomi", "Reja", "Sarflandi", "Qoldiq", "Holat"], rows)
    else:
        reja_jami = stock_df["reja_summa"].sum()
        sarf_jami = stock_df["haqiqiy_summa"].sum()
        qoldiq_jami = (stock_df["qoldiq"] * stock_df["narx"]).sum()
        tejalgan = max(0, reja_jami - sarf_jami)
        c1, c2, c3, c4 = st.columns(4)
        with c1: kpi_box("Smeta Byudjeti", f"{reja_jami/1e6:.2f} mln", "BIM dan sinxronlangan", "#3b82f6")
        with c2: kpi_box("Haqiqiy Sarf (M-29)", f"{sarf_jami/1e6:.2f} mln", f"O'zlashtirish: {int(sarf_jami/reja_jami*100) if reja_jami else 0}%", "#10b981")
        with c3: kpi_box("Ombor Qoldig'i", f"{qoldiq_jami/1e6:.2f} mln", "Joriy moddiy zaxira", "#f59e0b")
        with c4: kpi_box("Byudjet Zaxirasi", f"{tejalgan/1e6:.2f} mln", "Reja va sarf farqi", "#8b5cf6")
        st.write("")
        g1, g2 = st.columns([1.5, 1], gap="large")
        with g1:
            st.subheader("Smeta va Ombor Qoldiqlari Jadvali (M-29)")
            rows = ""
            for _, r in stock_df.iterrows():
                st_b = '<span class="st-pill st-err">Tugagan</span>' if r["qoldiq"] <= 0 else ('<span class="st-pill st-warn">Kam qoldi</span>' if r["qoldiq"] < 15 else '<span class="st-pill st-ok">Me\'yorda</span>')
                rows += f"<tr><td><b>{r['material_id']}</b></td><td>{r['nomi']}</td><td>{r['reja_hajm']}</td><td>{r['kirim_hajm']}</td><td>{r['sarf_hajm']}</td><td><b>{r['qoldiq']} {r['birlik']}</b></td><td>{r['narx']:,.0f}</td><td>{st_b}</td></tr>"
            html_table(["Kod", "Material", "Reja", "Kirim", "Sarf", "Qoldiq", "Narx", "Holat"], rows)
        with g2:
            st.subheader("Xarajatlar Taqsimoti")
            fig_pie = px.pie(stock_df, values="reja_summa", names="nomi", hole=0.5, color_discrete_sequence=px.colors.sequential.Tealgrn)
            fig_pie.update_layout(height=310, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="#0f172a", font=dict(color="#e2e8f0"), showlegend=False)
            st.plotly_chart(fig_pie, use_container_width=True)
    if can_edit:
        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            with st.container(border=True):
                st.subheader("Ombor Kirim-Chiqim (M-29 / T5)")
                mat_id = st.selectbox("Material", stock_df["material_id"], format_func=lambda x: stock_df[stock_df["material_id"]==x]["nomi"].values[0])
                amal = st.selectbox("Operatsiya", ["Chiqim (Sarf)", "Kirim (Qabul)"])
                miqdor = st.number_input("Miqdor", min_value=1.0, value=5.0)
                if st.button("Hujjatni tasdiqlash", type="primary", use_container_width=True):
                    tanlangan = stock_df[stock_df["material_id"] == mat_id].iloc[0]
                    if amal.startswith("Chiqim"):
                        if miqdor > tanlangan["qoldiq"]:
                            st.error(f"BLOKLANDI (T5): Omborda faqat {tanlangan['qoldiq']} {tanlangan['birlik']} qolgan!")
                        else:
                            conn.execute("UPDATE material_stock SET sarf_hajm = sarf_hajm + ? WHERE material_id = ?", (miqdor, mat_id))
                            conn.commit()
                            st.rerun()
                    else:
                        conn.execute("UPDATE material_stock SET kirim_hajm = kirim_hajm + ? WHERE material_id = ?", (miqdor, mat_id))
                        conn.commit()
                        st.rerun()
        with col_b:
            with st.container(border=True):
                st.subheader("Yangi material pozitsiyasi qo'shish")
                y_nom = st.text_input("Material nomi", placeholder="Masalan: Qum / Shag'al (Kamaz)")
                c_1, c_2 = st.columns(2)
                y_birlik = c_1.text_input("O'lchov birligi", value="m³")
                y_narx = c_2.number_input("Narxi (so'm)", min_value=1000, value=140000, step=1000)
                y_hajm = st.number_input("Reja va kirim hajmi", min_value=1.0, value=20.0)
                if st.button("Bazaga qo'shish", use_container_width=True) and y_nom:
                    y_id = f"MAT-{len(stock_df)+1:02d}"
                    conn.execute("INSERT INTO material_stock VALUES (?,?,?,?,?,?,?)", (y_id, y_nom, y_birlik, y_hajm, y_hajm, 0.0, y_narx))
                    conn.commit()
                    st.rerun()
    conn.close()
def render_kanban(can_create=False, can_move=False):
    conn = get_conn()
    cards_df = pd.read_sql("SELECT * FROM kanban_cards", conn)
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_box("Rejada", f"{len(cards_df[cards_df['holat']=='Rejada'])} ta", "Navbatdagi ishlar", "#64748b")
    with c2: kpi_box("Bajarilmoqda", f"{len(cards_df[cards_df['holat']=='Bajarilmoqda'])} ta", "Jarayondagi vazifalar", "#3b82f6")
    with c3: kpi_box("Tekshiruvda", f"{len(cards_df[cards_df['holat']=='Tekshiruvda'])} ta", "Prorab nazoratida", "#f59e0b")
    with c4: kpi_box("Tayyor", f"{len(cards_df[cards_df['holat']=='Tayyor'])} ta", "Qabul qilingan", "#10b981")
    st.write("")
    if can_create:
        with st.expander("+ Yangi topshiriq va foto-hisobot qo'shish (F10, F11)"):
            col1, col2, col3 = st.columns(3)
            sarlavha = col1.text_input("Topshiriq nomi")
            brigada = col2.selectbox("Brigada", ["1-brigada", "2-brigada", "3-brigada", "Tom ustalari", "Elektriklar"])
            dedlayn = col3.date_input("Muddat", datetime(2026, 12, 28))
            izoh = st.text_input("Izoh")
            foto = st.file_uploader("Foto-hisobot (PNG/JPG)", type=["png", "jpg", "jpeg"])
            if st.button("Kartochka yaratish", type="primary") and sarlavha:
                foto_bytes = foto.read() if foto else None
                conn.execute("INSERT INTO kanban_cards (sarlavha, brigada, holat, dedlayn, izoh, foto) VALUES (?,?,?,?,?,?)",
                             (sarlavha, brigada, "Rejada", dedlayn.strftime("%Y-%m-%d"), izoh, foto_bytes))
                conn.commit()
                st.rerun()
    ustunlar = [
        ("Rejada", "linear-gradient(90deg, #475569, #334155)", "#64748b"),
        ("Bajarilmoqda", "linear-gradient(90deg, #2563eb, #1d4ed8)", "#3b82f6"),
        ("Tekshiruvda", "linear-gradient(90deg, #d97706, #b45309)", "#f59e0b"),
        ("Tayyor", "linear-gradient(90deg, #059669, #047857)", "#10b981")
    ]
    cols = st.columns(4, gap="medium")
    for idx, (holat, grad, rang) in enumerate(ustunlar):
        with cols[idx]:
            st.markdown(f'<div class="kanban-header" style="background:{grad};">{holat.upper()}</div>', unsafe_allow_html=True)
            sub = cards_df[cards_df["holat"] == holat]
            for _, card in sub.iterrows():
                st.markdown(f"""
                <div class="k-card" style="border-left-color:{rang};">
                    <div style="font-weight:700; font-size:14.5px; color:#f8fafc;">{card['sarlavha']}</div>
                    <div style="margin:7px 0;"><span class="st-pill st-info">{card['brigada']}</span> &nbsp;<span style="font-size:12px; color:#94a3b8;">📅 {card['dedlayn']}</span></div>
                    <div style="font-size:12.5px; color:#cbd5e1;">{card['izoh']}</div>
                </div>
                """, unsafe_allow_html=True)
                if card["foto"]:
                    st.image(card["foto"], use_container_width=True)
                if can_move:
                    b1, b2 = st.columns([3, 1])
                    if holat != "Tayyor":
                        keyingi = ustunlar[idx + 1][0]
                        if b1.button(f"→ {keyingi}", key=f"btn_{card['karta_id']}", use_container_width=True):
                            conn.execute("UPDATE kanban_cards SET holat = ? WHERE karta_id = ?", (keyingi, card["karta_id"]))
                            if keyingi == "Tayyor":
                                conn.execute("UPDATE task_schedule SET bajarildi = MIN(100, bajarildi + 15) WHERE resurs = ?", (card["brigada"],))
                            conn.commit()
                            st.rerun()
                    if b2.button("🗑️", key=f"del_{card['karta_id']}", use_container_width=True):
                        conn.execute("DELETE FROM kanban_cards WHERE karta_id = ?", (card["karta_id"],))
                        conn.commit()
                        st.rerun()
    conn.close()
def render_db():
    st.subheader("Yagona Ma'lumotlar Bazasi Strukturasi (SQLite)")
    conn = get_conn()
    for tbl in ["projects", "bim_items", "task_schedule", "material_stock"]:
        st.markdown(f"**Jadval:** `{tbl}`")
        df = pd.read_sql(f"SELECT * FROM {tbl}", conn)
        headers = list(df.columns)
        rows = ""
        for _, r in df.iterrows():
            rows += "<tr>" + "".join([f"<td>{val}</td>" for val in r]) + "</tr>"
        html_table(headers, rows)
    conn.close()
if st.session_state.user is None:
    login_page()
    st.stop()
user = st.session_state.user
role = user["role"]
with st.sidebar:
    st.markdown(f"""
    <div style="background:linear-gradient(145deg, #1e293b, #0f172a); padding:16px; border-radius:14px; border:1px solid rgba(56,189,248,0.25); margin-bottom:16px;">
        <div style="font-size:11px; color:#94a3b8; font-weight:700; letter-spacing:0.06em;">FAOL FOYDALANUVCHI</div>
        <div style="font-size:17px; font-weight:800; color:#f8fafc; margin-top:4px;">{user['full_name']}</div>
        <div style="margin-top:8px;"><span class="st-pill st-info">{role}</span></div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Chiqish (Rolni almashtirish)", type="primary", use_container_width=True):
        st.session_state.user = None
        st.rerun()
    st.divider()
    conn = get_conn()
    prj = pd.read_sql("SELECT * FROM projects", conn).iloc[0]
    st.markdown(f"""
    **Obyekt pasporti:**
    - **Nomi:** {prj['nomi']}
    - **Manzil:** {prj['manzili']}
    - **Maydon:** {prj['maydoni']} m²
    - **Tarkib:** {prj['xonalar']} xona, {prj['qavatlar']} qavat
    - **Muddat:** {prj['boshlanish']} → {prj['tugash']}
    """)
    st.divider()
    if st.button("Bazani boshlang'ich holatga qaytarish", use_container_width=True):
        seed_data(conn.cursor())
        conn.commit()
        conn.close()
        st.rerun()
    conn.close()
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-title">{role} — Ishchi Paneli</div>
    <div class="hero-sub">Obyekt: {prj['nomi']} ({prj['maydoni']} m²) | Mas'ul: {user['full_name']} ({user['lavozim']})</div>
</div>
""", unsafe_allow_html=True)
if role == "Loyihachi-muhandis":
    render_bim(can_edit=True)
elif role == "Loyiha menejeri":
    t1, t2, t3 = st.tabs(["📊 Kalendar Reja (MS Project)", "📋 Brigadalar Nazorati (Trello)", "🗄️ Yagona Ma'lumotlar Bazasi"])
    with t1: render_gantt(can_edit=True)
    with t2: render_kanban(can_create=False, can_move=True)
    with t3: render_db()
elif role == "Hisobchi-smetachi":
    render_1c(can_edit=True, hide_prices=False)
elif role == "Prorab va ustalar":
    st.warning("🔒 Xavfsizlik nazorati (RBAC - T8): Moliyaviy smeta va byudjet narxlari ushbu rol uchun yopilgan.")
    render_kanban(can_create=True, can_move=True)
elif role == "Buyurtmachi":
    t1, t2, t3, t4 = st.tabs(["🏠 Uy Chizmasi", "📊 Obyekt Grafiki", "📸 Foto-hisobotlar", "📦 Materiallar Hisoboti"])
    with t1: render_bim(can_edit=False)
    with t2: render_gantt(can_edit=False)
    with t3: render_kanban(can_create=False, can_move=False)
    with t4: render_1c(can_edit=False, hide_prices=True)