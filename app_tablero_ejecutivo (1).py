import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF
from streamlit_option_menu import option_menu

# =========================================================
# 1. CONFIGURACIÓN E IDENTIDAD VISUAL
# =========================================================
st.set_page_config(
    page_title="Tablero de decisión: mantenimiento MIG",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paleta: se conserva el verde azulado y el amarillo del tablero original.
INK = "#14262B"
MUTED = "#5B6B72"
LINE = "#DCE2E4"
BG = "#F3F5F5"
TEAL = "#1A4D54"        # identidad y E2
TEAL_MID = "#2A9D8F"    # positivo
AMBER = "#E09F1F"       # E1 (preventivo fijo)
YELLOW = "#FFB703"      # filete del encabezado
STEEL = "#8696A0"       # E0 (referencia)
CORAL = "#C1473B"       # paradas no programadas / negativo
FONT = "IBM Plex Sans, Segoe UI, Arial, sans-serif"

URL_SHEETS_CSV_DEFAULT = "https://docs.google.com/spreadsheets/d/e/2PACX-1vStnyYfi0vFkc202Y9nviwH1WAOVjB4ol1DiVlngVqvYMN8DSg5yO0eV7CtK1rz9g-Sp5rBJxqBCC-i/pub?gid=862398109&single=true&output=csv"
URL_FORMS_DEFAULT = "https://forms.gle/GVsfzb8w9zd3U7FR7"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

.stApp { background-color: @BG@; font-family: @FONT@; color: @INK@; font-variant-numeric: tabular-nums; }
.block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1320px; }
h1, h2, h3, h4, h5 { font-family: @FONT@; color: @INK@; letter-spacing: -0.01em; }
h3 { font-size: 1.25rem; font-weight: 600; margin-bottom: .2rem; }
h4 { font-size: 1.02rem; font-weight: 600; margin-top: .4rem; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

section[data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid @LINE@; }
section[data-testid="stSidebar"] h3 { font-size: 1.0rem; margin-top: .4rem; }

/* Encabezado */
.banner { background: @TEAL@; border-bottom: 4px solid @YELLOW@; border-radius: 6px; padding: 22px 28px 20px 28px; margin-bottom: 14px; }
.banner h1 { color: #FFFFFF !important; font-size: 1.65rem; font-weight: 600; margin: 0 0 4px 0; padding: 0; }
.banner p { color: #CFE3E2; margin: 0 0 14px 0; font-size: .95rem; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip { border: 1px solid rgba(255,255,255,.35); color: #FFFFFF; border-radius: 4px; padding: 3px 10px; font-size: .82rem; }
.chip b { color: @YELLOW@; font-weight: 600; }

/* Franja de indicadores */
.kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); background: #FFFFFF; border: 1px solid @LINE@; border-radius: 6px; margin: 6px 0 18px 0; }
.kpi { padding: 16px 20px; border-left: 1px solid @LINE@; }
.kpi:first-child { border-left: none; }
.kpi .lbl { font-size: .82rem; color: @MUTED@; margin-bottom: 4px; }
.kpi .val { font-size: 1.85rem; font-weight: 600; line-height: 1.15; color: @INK@; }
.kpi .nota { font-size: .82rem; margin-top: 4px; color: @MUTED@; }
.kpi .nota.ok { color: #1B7F72; }
.kpi .nota.bad { color: @CORAL@; }
.kpi .nota.p1 { color: #8A5A00; }
.kpi .nota.p2 { color: @TEAL@; }

/* Panel de decisión */
.decision { background: #FFFFFF; border: 1px solid @LINE@; border-left: 8px solid @STEEL@; border-radius: 6px; padding: 22px 28px 8px 28px; margin: 4px 0 18px 0; }
.decision.e2 { border-left-color: @TEAL@; }
.decision.e1 { border-left-color: @AMBER@; }
.decision .t { font-size: 1.55rem; font-weight: 600; line-height: 1.2; margin-bottom: 6px; }
.decision .d { color: @MUTED@; font-size: .95rem; max-width: 78ch; line-height: 1.5; }
.gauge-wrap { position: relative; padding: 30px 0 30px 0; margin-top: 6px; }
.gauge { position: relative; height: 10px; background: #E3E8EA; border-radius: 5px; }
.gauge .gz { height: 100%; background: @TEAL_MID@; opacity: .85; border-radius: 5px 0 0 5px; }
.gauge .mk { position: absolute; top: -5px; width: 3px; height: 20px; transform: translateX(-50%); border-radius: 1px; }
.gauge .mk.star { background: @INK@; }
.gauge .mk.cur.ok { background: @TEAL@; }
.gauge .mk.cur.bad { background: @CORAL@; }
.gauge-wrap .lab { position: absolute; font-size: .82rem; white-space: nowrap; transform: translateX(-50%); color: @INK@; }
.gauge-wrap .lab.top { top: 0; }
.gauge-wrap .lab.bot { bottom: 0; }
.gauge-wrap .lab.bad { color: @CORAL@; font-weight: 600; }
.gauge-wrap .lab.ok { color: @TEAL@; font-weight: 600; }
.gauge-cap { color: @MUTED@; font-size: .82rem; margin: -6px 0 14px 0; }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); border-top: 1px solid @LINE@; margin: 0 -28px; }
.stat { padding: 14px 28px 16px 28px; border-left: 1px solid @LINE@; }
.stat:first-child { border-left: none; }
.stat .lbl { font-size: .82rem; color: @MUTED@; margin-bottom: 2px; }
.stat .val { font-size: 1.35rem; font-weight: 600; }
.stat .nota { font-size: .82rem; color: @MUTED@; margin-top: 2px; }
.stat .nota.ok { color: #1B7F72; }
.stat .nota.bad { color: @CORAL@; }
.stat .nota.p1 { color: #8A5A00; }
.stat .nota.p2 { color: @TEAL@; }
.accion { background: #FFFFFF; border: 1px solid @LINE@; border-left: 4px solid @YELLOW@; border-radius: 6px; padding: 12px 18px; margin: -6px 0 18px 0; font-size: .93rem; line-height: 1.5; max-width: 110ch; }
.accion b { font-weight: 600; }

/* Bloques de texto */
.bloque { background: #FFFFFF; border: 1px solid @LINE@; border-radius: 6px; padding: 14px 18px; font-size: .92rem; line-height: 1.55; margin-bottom: 12px; }
.bloque .g { display: flex; gap: 10px; align-items: baseline; margin: 4px 0; }
.bloque .sw { width: 10px; height: 10px; border-radius: 2px; flex: none; position: relative; top: 1px; }
.bloque .tit { font-weight: 600; margin-bottom: 4px; }

/* Tabla de evidencia */
.evid { background: #FFFFFF; border: 1px solid @LINE@; border-radius: 6px; padding: 6px 18px 10px 18px; overflow-x: auto; }
.evid table { width: 100%; border-collapse: collapse; font-size: .9rem; }
.evid th { text-align: left; font-weight: 600; color: @MUTED@; font-size: .82rem; padding: 10px 10px 8px 0; border-bottom: 1px solid @LINE@; }
.evid td { padding: 9px 10px 9px 0; border-bottom: 1px solid #EEF1F2; vertical-align: top; }
.evid tr:last-child td { border-bottom: none; }
.tag { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: .78rem; font-weight: 600; white-space: nowrap; }
.tag.confirmado { background: #DDF0EC; color: #14574D; }
.tag.estimado { background: #FCEFD2; color: #7A5200; }
.tag.supuesto { background: #E8ECEE; color: #3E4D54; }
.tag.sensibilidad { background: #E3EEF0; color: @TEAL@; }

.pie { color: @MUTED@; font-size: .82rem; border-top: 1px solid @LINE@; margin-top: 28px; padding-top: 12px; max-width: 110ch; }

/* Botones */
div[data-testid="stLinkButton"] a, div[data-testid="stDownloadButton"] button, div[data-testid="stButton"] button {
    border-radius: 4px; border: 1px solid @TEAL@; color: @TEAL@; background: #FFFFFF; font-weight: 500;
}
div[data-testid="stLinkButton"] a:hover, div[data-testid="stDownloadButton"] button:hover, div[data-testid="stButton"] button:hover { background: @TEAL@; color: #FFFFFF; }
</style>
"""
for _k, _v in {
    "@BG@": BG, "@FONT@": FONT, "@INK@": INK, "@LINE@": LINE, "@TEAL@": TEAL, "@YELLOW@": YELLOW,
    "@MUTED@": MUTED, "@CORAL@": CORAL, "@STEEL@": STEEL, "@TEAL_MID@": TEAL_MID, "@AMBER@": AMBER,
}.items():
    CSS = CSS.replace(_k, _v)
st.markdown(CSS, unsafe_allow_html=True)


# =========================================================
# 2. DATOS: TABLA 1 Y GOOGLE SHEETS
# =========================================================
@st.cache_data(ttl=60)
def cargar_datos_google_sheets(url_csv):
    if not url_csv:
        return pd.DataFrame(), False
    try:
        df = pd.read_csv(url_csv, storage_options={"User-Agent": "Mozilla/5.0"})
        df.columns = df.columns.str.strip()
        return df, True
    except Exception:
        return pd.DataFrame(), False


@st.cache_data
def obtener_tabla1():
    """Tabla 1: 85 paradas y 250 horas estimadas por jefatura de planta."""
    df = pd.DataFrame([
        {"Causa": "Sin preventivo", "Eventos": 28, "Horas": 76.0, "Política Objetivo": "E1 (Preventivo fijo)"},
        {"Causa": "Desgaste", "Eventos": 28, "Horas": 79.0, "Política Objetivo": "E2 (Inspección con alerta)"},
        {"Causa": "Lubricación", "Eventos": 6, "Horas": 21.0, "Política Objetivo": "E2 (Inspección con alerta)"},
        {"Causa": "Otras causas", "Eventos": 23, "Horas": 74.0, "Política Objetivo": "No intervenido en modelo"},
    ])
    df["Porcentaje (%)"] = df["Horas"] / df["Horas"].sum() * 100.0
    return df


# ==== INICIO MOTOR ANALÍTICO ================================
# Supuestos de calendario
DIAS = 192
HORAS_TURNO = 8
N_EQUIPOS = 3
INTERVALO_E1 = 120.0                      # horas entre preventivos fijos
T_REF = float(DIAS * HORAS_TURNO * N_EQUIPOS)   # 4,608 h-máquina
N_REF = float(DIAS * N_EQUIPOS)                 # 576 turnos-máquina
HORAS_POR_EQUIPO = DIAS * HORAS_TURNO           # 1,536 h


def parametros_desde_tabla1(df):
    """Deriva de la Tabla 1 todas las constantes que usa el modelo (P0, 76 h, 100 h, 34 eventos)."""
    e1 = df[df["Política Objetivo"].str.startswith("E1")]
    e2 = df[df["Política Objetivo"].str.startswith("E2")]
    return {
        "P0": float(df["Horas"].sum()),            # 250 h
        "EV_TOTAL": int(df["Eventos"].sum()),      # 85 eventos
        "H_E1": float(e1["Horas"].sum()),          # 76 h
        "EV_E1": int(e1["Eventos"].sum()),         # 28 eventos
        "H_E2": float(e2["Horas"].sum()),          # 100 h
        "EV_E2": int(e2["Eventos"].sum()),         # 34 eventos
    }


DF_T1 = obtener_tabla1()
PAR = parametros_desde_tabla1(DF_T1)
INTERVENCIONES_E1 = N_EQUIPOS * int(HORAS_POR_EQUIPO // INTERVALO_E1)   # 3 x 12 = 36


def calcular_modelo(d, m, h, T=T_REF, N=N_REF):
    """
    Ecuaciones del modelo:
      E0: P0 = 250, H0 = 0, L0 = 250
      E1: P1 = 250 - 76 = 174; H1 = 36 h; L1 = P1 + H1
      E2: P2 = 250 - 100 d; H2 = (N m / 60) + 34 d h; L2 = P2 + H2
      Balance: dL = L1 - L2
      Equilibrio: m* = [100 d - 76 + (36 - 34 d) h] / (N / 60)
    """
    P0, H_E1, H_E2, EV_E2 = PAR["P0"], PAR["H_E1"], PAR["H_E2"], PAR["EV_E2"]
    factor_inspeccion = N / 60.0   # 9.6 h por cada minuto de inspección por turno-máquina

    P0_ = P0
    L0 = P0_
    Dmec0 = (T - P0_) / T * 100.0

    P1 = P0 - H_E1
    H1 = INTERVENCIONES_E1 * h
    L1 = P1 + H1
    Dmec1 = (T - P1) / T * 100.0

    P2 = P0 - H_E2 * d
    H2_insp = factor_inspeccion * m
    H2_interv = EV_E2 * d * h
    H2 = H2_insp + H2_interv
    L2 = P2 + H2
    Dmec2 = (T - P2) / T * 100.0

    delta_L = L1 - L2
    m_star = (H_E2 * d - H_E1 + (INTERVENCIONES_E1 - EV_E2 * d) * h) / factor_inspeccion

    d_meta_95 = max(0.0, (P0 - 0.05 * T) / H_E2)
    d_igual_E1 = (P0 - P1) / H_E2

    return {
        "T": T, "N": N, "d": d, "m": m, "h": h,
        "E0": {"nombre": "E0 (Referencia)", "P": P0_, "H": 0.0, "L": L0, "Dmec": Dmec0},
        "E1": {"nombre": "E1 (Preventivo fijo)", "P": P1, "H": H1, "L": L1, "Dmec": Dmec1},
        "E2": {"nombre": "E2 (Inspección con alerta)", "P": P2, "H": H2, "H_insp": H2_insp,
               "H_interv": H2_interv, "L": L2, "Dmec": Dmec2},
        "delta_L": delta_L,
        "m_star": m_star,
        "d_meta_95": d_meta_95,
        "d_igual_E1": d_igual_E1,
    }


def generar_tabla3_sensibilidad():
    """Reproduce los 18 resultados de la Tabla 3."""
    filas = []
    for d_pct in [50, 100]:
        for h_val in [0.5, 1.0, 2.0]:
            fila = {"Detección d (%)": f"{d_pct}%", "Intervención h (h)": f"{h_val:g}"}
            for m_val in [1.0, 2.0, 3.0]:
                dl = calcular_modelo(d=d_pct / 100.0, m=m_val, h=h_val)["delta_L"]
                fila[f"ΔL con m = {m_val:g} min (h)"] = round(dl, 1)
            filas.append(fila)
    return pd.DataFrame(filas)
# ==== FIN MOTOR ANALÍTICO ===================================

M_STAR_REF = calcular_modelo(d=1.0, m=0.0, h=2.0)["m_star"]   # 2.92 min con d = 100 %, h = 2 h

# Valores de referencia de los controles y escala del indicador de holgura
REF = {"d_pct": 100, "m_min": 10.0, "h_hora": 2.0}
T_OPCIONES = [
    "Referencia: 4,608.0 h (192 días × 8 h × 3 eq.)",
    "Sensibilidad -10%: 4,147.2 h",
    "Sensibilidad +10%: 5,068.8 h",
]
M_ESCALA = 15.0   # mismo máximo que el control de inspección

# Calidad de la evidencia: (nombre gerencial, nombre técnico, valor, origen, tipo)
EVIDENCIA = [
    ("Periodo y equipos", "Periodo y equipos", "2 ene – 28 sep 2025; 3 soldadoras MIG", "Empresa", "Confirmado"),
    ("Paradas no programadas", "Paradas no programadas", "85 eventos; unas 250 h", "Jefatura de planta", "Estimado"),
    ("Causa de cada parada", "Distribución por causa", "Sin preventivo, desgaste, lubricación y otras{T1}", "Jefatura de planta, sobre categorías de la empresa", "Estimado"),
    ("Horas de operación del periodo", "Calendario programado (T)", "192 × 8 × 3 = 4,608 h; 576 turnos-máquina", "Calendario sin descontar feriados", "Supuesto"),
    ("Variación del calendario", "Variación de T", "4,147.2; 4,608 y 5,068.8 h (±10 %)", "Análisis de sensibilidad", "Sensibilidad"),
    ("Preventivo fijo", "Preventivo fijo (E1)", "Cada 120 h por máquina; 36 intervenciones", "Diseño del escenario", "Supuesto"),
    ("Fallas que detecta la inspección", "Detección en E2 (d)", "0 a 100 % sobre 34 eventos y 100 h", "Diseño del escenario", "Supuesto"),
    ("Duración de cada inspección", "Duración de inspección (m)", "1, 2 y 3 min en sensibilidad; 10 min de referencia", "Diseño del escenario", "Supuesto"),
    ("Duración de cada intervención", "Duración de intervención (h)", "0.5, 1 y 2 h; igual en preventivo fijo e inspección con alerta", "Diseño del escenario", "Supuesto"),
]


# =========================================================
# 3. UTILIDADES DE PRESENTACIÓN
# =========================================================
es_gerencial = True   # se actualiza desde la barra lateral


def tx(g, t):
    """Devuelve el texto de la vista gerencial o el de la vista técnica."""
    return g if es_gerencial else t


def ref(tabla):
    """Referencia a la tabla del artículo: solo en la vista técnica."""
    return "" if es_gerencial else f" ({tabla})"


def kpi_strip(items):
    """items: lista de (etiqueta, valor, nota, tono) con tono en {'ok','bad',''}."""
    celdas = "".join(
        f'<div class="kpi"><div class="lbl">{lbl}</div><div class="val">{val}</div>'
        f'<div class="nota {tono}">{nota}</div></div>'
        for lbl, val, nota, tono in items
    )
    st.markdown(f'<div class="kpi-strip">{celdas}</div>', unsafe_allow_html=True)


def base_layout(height, **extra):
    layout = dict(
        height=height,
        font=dict(family=FONT, color=INK, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=12)),
        xaxis=dict(showgrid=False, linecolor=LINE, tickfont=dict(size=12)),
        yaxis=dict(gridcolor="#E6EBED", zeroline=False, linecolor=LINE),
    )
    layout.update(extra)
    return layout


def _pos(valor):
    """Posición porcentual de un valor de m sobre la escala del indicador de holgura."""
    return min(max(valor / M_ESCALA, 0.0), 1.0) * 100.0


def panel_decision(res, d_pct, m_min, h_hora, delta_L, rob_pos, rob_tot):
    """Panel principal: veredicto, holgura de inspección frente a m* y robustez."""
    m_star = res["m_star"]
    if delta_L > 0:
        clase = "e2"
        titulo = tx("Conviene la inspección con alerta", "Conviene E2: inspección con alerta")
        detalle = tx(
            f"Con {d_pct}% de detección, {m_min:.1f} min por inspección y {h_hora:.1f} h por intervención, la inspección con alerta "
            f"ahorra {delta_L:.1f} h en total frente al preventivo fijo.",
            f"Con d = {d_pct}%, m = {m_min:.1f} min y h = {h_hora:.1f} h, E2 compromete {delta_L:.1f} h menos que el preventivo fijo (E1).")
    elif delta_L < 0:
        clase = "e1"
        titulo = tx("Conviene el preventivo fijo", "Conviene E1: preventivo fijo")
        detalle = tx(
            f"Con {d_pct}% de detección, {m_min:.1f} min por inspección y {h_hora:.1f} h por intervención, la inspección con alerta "
            f"cuesta {abs(delta_L):.1f} h más en total que el preventivo fijo.",
            f"Con d = {d_pct}%, m = {m_min:.1f} min y h = {h_hora:.1f} h, E2 compromete {abs(delta_L):.1f} h más que el preventivo fijo (E1).")
    else:
        clase = "tie"
        titulo = "Empate técnico"
        detalle = f"Ambas políticas comprometen {res['E1']['L']:.1f} h."

    dentro = m_min <= m_star
    tono_m = "ok" if dentro else "bad"

    # Indicador de holgura: zona sombreada = valores de m con los que E2 ahorra horas
    ancho_ok = _pos(max(m_star, 0.0))
    marca_star = ""
    etiqueta_star = ""
    if m_star > 0:
        marca_star = f'<div class="mk star" style="left:{_pos(m_star):.2f}%"></div>'
        etiqueta_star = (f'<div class="lab top" style="left:clamp(8%,{_pos(m_star):.2f}%,92%)">'
                         f'{tx(f"Máximo por inspección = {m_star:.2f} min", f"Equilibrio m* = {m_star:.2f} min")}</div>')
    marca_cur = f'<div class="mk cur {tono_m}" style="left:{_pos(m_min):.2f}%"></div>'
    etiqueta_cur = (f'<div class="lab bot {tono_m}" style="left:clamp(8%,{_pos(m_min):.2f}%,92%)">'
                    f'{tx(f"Inspección actual = {m_min:.1f} min", f"Inspección actual m = {m_min:.1f} min")}</div>')
    gauge = (f'<div class="gauge-wrap">{etiqueta_star}'
             f'<div class="gauge"><div class="gz" style="width:{ancho_ok:.2f}%"></div>{marca_star}{marca_cur}</div>'
             f'{etiqueta_cur}</div>')
    if m_star > 0:
        cap = (f"Escala de 0 a {M_ESCALA:.0f} min por soldadora y turno. En la zona sombreada la inspección con alerta "
               f"ahorra horas frente al preventivo fijo.")
    else:
        cap = tx("Con estos supuestos, el preventivo fijo conviene sin importar cuánto dure la inspección.",
                 "Con estos valores de d y h no existe una inspección positiva con la que E2 ahorre horas frente a E1.")

    holg = m_star - m_min
    if m_star <= 0:
        nota_h, tono_h = tx("El preventivo conviene con cualquier duración", "E1 conviene con cualquier m"), "bad"
    elif holg >= 0:
        nota_h, tono_h = tx("Cada inspección cabe en el máximo", "Inspección dentro del límite"), "ok"
    else:
        nota_h, tono_h = tx("Cada inspección se pasa del máximo", "Inspección por encima del límite"), "bad"

    if delta_L > 0:
        s1 = (tx("Horas que ahorra la inspección con alerta", "Balance a favor de E2 (ΔL = L₁ − L₂)"),
              tx(f"{delta_L:.1f} h", f"{delta_L:+.1f} h"), tx("frente al preventivo fijo", "Positivo: gana E2"), "p2")
    elif delta_L < 0:
        s1 = (tx("Horas extra que cuesta la inspección con alerta", "Balance a favor de E2 (ΔL = L₁ − L₂)"),
              tx(f"{abs(delta_L):.1f} h", f"{delta_L:+.1f} h"), tx("frente al preventivo fijo", "Negativo: gana E1"), "p1")
    else:
        s1 = (tx("Diferencia de horas totales", "Balance a favor de E2 (ΔL = L₁ − L₂)"), "0.0 h", "Empate", "")

    rob_lbl = tx("En cuántos casos gana la inspección", "Robustez" + ref("Tabla 3"))
    stats = (
        f'<div class="stats">'
        f'<div class="stat"><div class="lbl">{s1[0]}</div><div class="val">{s1[1]}</div><div class="nota {s1[3]}">{s1[2]}</div></div>'
        f'<div class="stat"><div class="lbl">{tx("Margen en el tiempo de inspección", "Holgura de inspección (m* − m)")}</div>'
        f'<div class="val">{holg:+.2f} min</div><div class="nota {tono_h}">{nota_h}</div></div>'
        f'<div class="stat"><div class="lbl">{tx("Horas que consumen las inspecciones", "Tiempo de inspección en E2")}</div>'
        f'<div class="val">{res["E2"]["H_insp"]:.1f} h</div>'
        f'<div class="nota">de {res["E2"]["H"]:.1f} h de {tx("trabajo planificado", "carga planificada")}</div></div>'
        f'<div class="stat"><div class="lbl">{rob_lbl}</div>'
        f'<div class="val">{rob_pos} de {rob_tot}</div>'
        f'<div class="nota">{tx("combinaciones de supuestos probadas", "combinaciones donde gana E2")}</div></div>'
        f'</div>'
    )
    st.markdown(
        f'<div class="decision {clase}"><div class="t">{titulo}</div><div class="d">{detalle}</div>'
        f'{gauge}<div class="gauge-cap">{cap}</div>{stats}</div>',
        unsafe_allow_html=True,
    )

    # Qué hacer ahora
    if delta_L < 0 and m_star > 0:
        accion = (f"Medir en planta cuánto dura realmente cada inspección. Si puede bajar de {m_star:.1f} min por soldadora y turno, "
                  f"la inspección con alerta pasa a convenir.")
    elif delta_L < 0:
        accion = ("Con estos supuestos el preventivo fijo conviene con cualquier duración de inspección. "
                  "Revisa la detección y la duración de las intervenciones antes de volver a comparar.")
    elif delta_L > 0:
        accion = (f"Medir en planta cuánto dura realmente cada inspección para confirmar que no pasa de {m_star:.1f} min "
                  f"por soldadora y turno, y cuántas alertas terminan en una intervención.")
    else:
        accion = "Medir en planta la duración de la inspección y la detección para desempatar."
    st.markdown(f'<div class="accion"><b>Qué hacer ahora.</b> {accion}</div>', unsafe_allow_html=True)


def tabla_evidencia_html():
    filas = "".join(
        f'<tr><td><b>{tx(pg, pt)}</b></td><td>{v.replace("{T1}", ref("Tabla 1"))}</td><td>{o}</td>'
        f'<td><span class="tag {t.lower()}">{t}</span></td></tr>'
        for pg, pt, v, o, t in EVIDENCIA
    )
    return (f'<div class="evid"><table><thead><tr><th>{tx("Dato", "Parámetro")}</th><th>Valor</th><th>Origen</th><th>Tipo</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


def _t(s):
    return str(s).encode("latin-1", "replace").decode("latin-1")


def _linea(pdf, txt, alto=6, align="L"):
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, alto, _t(txt), align=align)


def generar_reporte_pdf(res, escenario_sel, total_lup):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 15)
    _linea(pdf, "REPORTE ANALITICO DE MANTENIMIENTO MIG", 10, "C")
    pdf.set_font("Arial", "", 10)
    _linea(pdf, f"Calendario T = {res['T']:,.1f} h-maquina (N = {int(res['N'])} turnos) | Escenario activo: {escenario_sel}", 7, "C")
    pdf.ln(4)

    dl = round(res["delta_L"], 6)
    if dl > 0:
        criterio = "FAVORECE A E2 (la inspeccion con alerta consume menos horas totales)"
        decision = "Conviene E2 (inspeccion con alerta)"
    elif dl < 0:
        criterio = "FAVORECE A E1 (el preventivo fijo consume menos horas totales)"
        decision = "Conviene E1 (preventivo fijo)"
    else:
        criterio = "EMPATE TECNICO (L1 = L2)"
        decision = "Empate tecnico"

    pdf.set_font("Arial", "B", 12)
    _linea(pdf, "RESULTADO PARA LA DECISION", 8)
    pdf.set_font("Arial", "", 10)
    _linea(pdf, f"- {decision}: Delta L = {dl:+.1f} h, m* = {res['m_star']:.2f} min, m evaluado = {res['m']:.2f} min")
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    _linea(pdf, "1. PARAMETROS EVALUADOS", 8)
    pdf.set_font("Arial", "", 10)
    _linea(pdf, f"- Fraccion de deteccion supuesta (d): {res['d']*100:.1f}% ({res['d']:.3f})")
    _linea(pdf, f"- Duracion de inspeccion por turno-maquina (m): {res['m']:.2f} min")
    _linea(pdf, f"- Duracion de cada intervencion (h): {res['h']:.2f} h/intervencion")
    _linea(pdf, f"- Registros LUP-01 capturados en nube (Google Sheets): {total_lup} respuestas")
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    _linea(pdf, "2. COMPARATIVA DE ESCENARIOS (TABLA 2)", 8)
    pdf.set_font("Arial", "", 10)
    for k in ["E0", "E1", "E2"]:
        e = res[k]
        _linea(pdf, f"- {e['nombre']}: Pi = {e['P']:.1f} h | Hi = {e['H']:.1f} h | Dmec = {e['Dmec']:.2f}% | Li = {e['L']:.1f} h")
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    _linea(pdf, "3. BALANCE DE HORAS Y PUNTO DE EQUILIBRIO", 8)
    pdf.set_font("Arial", "", 10)
    _linea(pdf, f"- Diferencia de balance (Delta L = L1 - L2): {dl:+.1f} h -> {criterio}")
    _linea(pdf, f"- Duracion de inspeccion de equilibrio (m*): {res['m_star']:.2f} min/turno-maquina")
    _linea(pdf, f"- Deteccion minima para Dmec >= 95%: {res['d_meta_95']*100:.1f}% | Para igualar E1: {res['d_igual_E1']*100:.1f}%")
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    _linea(pdf, "4. ALCANCE Y LIMITES", 8)
    pdf.set_font("Arial", "", 10)
    _linea(pdf, "- Criterio analitico sobre agregados estimados por la jefatura de planta y supuestos de diseno.")
    _linea(pdf, "- No mide la efectividad de la inspeccion ni predice resultados; no aplica a otras empresas ni a equipos individuales.")
    _linea(pdf, "- El balance de horas no equivale a disponibilidad operativa: excluye preparacion y otras perdidas.")
    _linea(pdf, "- Antes de adoptar la regla se requiere medir en planta la inspeccion, la deteccion y la duracion de las intervenciones.")

    out = pdf.output(dest="S")
    return bytes(out) if isinstance(out, (bytes, bytearray)) else out.encode("latin-1")


# =========================================================
# 4. BARRA LATERAL
# =========================================================
for _k, _v in {**REF, "T_opcion": T_OPCIONES[0]}.items():
    st.session_state.setdefault(_k, _v)


def _restablecer():
    for k, v in {**REF, "T_opcion": T_OPCIONES[0]}.items():
        st.session_state[k] = v


with st.sidebar:
    vista = st.radio("Vista", ["Gerencial", "Técnica"], horizontal=True, key="vista",
                     help="Gerencial: lenguaje de planta. Técnica: símbolos del artículo y referencias a sus tablas.")
    es_gerencial = (vista == "Gerencial")

    st.markdown("### Celda de soldadura MIG")
    st.caption("Tres soldadoras (EQ-01 a EQ-03). Ajusta los supuestos y el tablero recalcula la decisión.")

    NOMBRE_ESC = {
        "E2": tx("Inspección con alerta", "E2 (Inspección con alerta)"),
        "E1": tx("Preventivo fijo", "E1 (Preventivo fijo)"),
        "E0": tx("Situación actual", "E0 (Referencia)"),
    }
    esc_opciones = [NOMBRE_ESC["E2"], NOMBRE_ESC["E1"], NOMBRE_ESC["E0"]]
    escenario_sel = st.radio("Escenario destacado", esc_opciones, index=0)
    clave_esc = next(k for k, v in NOMBRE_ESC.items() if v == escenario_sel)

    st.markdown("### Supuestos del modelo")
    d_pct = st.slider(
        "Detección de fallas por la inspección (%)", 0, 100, step=5, key="d_pct",
        help="Fracción de fallas que la inspección detecta, sobre 34 eventos y 100 h (desgaste más lubricación). Símbolo d. Referencia: 100 %.",
    )
    m_min = st.slider(
        "Duración de cada inspección (min por soldadora y turno)", 0.0, M_ESCALA, step=0.5, key="m_min",
        help=f"Símbolo m. Referencia conservadora de diseño: 10 min. Punto de equilibrio con d = 100 % y h = 2 h: {M_STAR_REF:.2f} min.",
    )
    h_hora = st.select_slider(
        "Duración de cada intervención (h)",
        options=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0], key="h_hora",
        help="Símbolo h. Duración de cada intervención planificada, igual en ambas políticas. Referencia: 2.0 h.",
    )
    T_opcion = st.selectbox("Horas de operación del periodo (h-máquina)", T_OPCIONES, key="T_opcion",
                            help="Símbolo T. Calendario supuesto sin descontar feriados.")
    T_val = T_REF * (0.9 if "-10%" in T_opcion else 1.1 if "+10%" in T_opcion else 1.0)

    es_referencia = (d_pct == REF["d_pct"] and m_min == REF["m_min"]
                     and h_hora == REF["h_hora"] and T_opcion == T_OPCIONES[0])
    st.caption("Supuestos de referencia." if es_referencia else "Supuestos modificados respecto de la referencia.")
    st.button("Volver a la referencia", on_click=_restablecer, disabled=es_referencia, use_container_width=True)

    st.divider()
    st.markdown("### Captura en campo")
    st.link_button("Abrir formulario LUP-01", URL_FORMS_DEFAULT, use_container_width=True)
    with st.expander("Conexión de datos (Google Sheets)"):
        url_sheets = st.text_input("URL del CSV publicado", value=URL_SHEETS_CSV_DEFAULT)

# =========================================================
# 5. CÁLCULO Y ENCABEZADO
# =========================================================
res = calcular_modelo(d=d_pct / 100.0, m=m_min, h=h_hora, T=T_val, N=N_REF)
df_gs, gs_conectado = cargar_datos_google_sheets(url_sheets)
total_lup = len(df_gs) if gs_conectado else 0

esc_actual = res[clave_esc]
delta_L = round(res["delta_L"], 6)   # evita falsos "no empate" por redondeo de punto flotante

# Robustez: en cuántas de las 18 combinaciones de la Tabla 3 gana E2
DF_T3 = generar_tabla3_sensibilidad()
COLS_DL = [c for c in DF_T3.columns if c.startswith("ΔL")]
ROB_POS = int((DF_T3[COLS_DL] > 0).to_numpy().sum())
ROB_TOT = int(DF_T3[COLS_DL].size)

with st.sidebar:
    st.divider()
    st.markdown("### Informe")
    st.download_button(
        label="Descargar informe (PDF)",
        data=generar_reporte_pdf(res, escenario_sel, total_lup),
        file_name=f"Reporte_Mantenimiento_MIG_{clave_esc}.pdf",
        mime="application/pdf",
        key="pdf_lateral",
        use_container_width=True,
    )

if es_gerencial:
    chips = (f'<span class="chip">Operación: <b>{res["T"]:,.0f}</b> h-máquina</span>'
             f'<span class="chip">Turnos: <b>{int(N_REF)}</b> turnos-máquina</span>'
             f'<span class="chip">Criterio: <b>horas totales perdidas</b></span>'
             f'<span class="chip">Base: <b>{PAR["EV_TOTAL"]}</b> paradas y <b>{PAR["P0"]:.0f}</b> h estimadas</span>')
    subtitulo = "¿Conviene que los operarios inspeccionen en cada turno o programar el mantenimiento preventivo?"
else:
    chips = (f'<span class="chip">T = <b>{res["T"]:,.1f}</b> h-máquina</span>'
             f'<span class="chip">N = <b>{int(N_REF)}</b> turnos-máquina</span>'
             f'<span class="chip">Criterio: <b>Lᵢ = Pᵢ + Hᵢ</b></span>'
             f'<span class="chip">Base: <b>{PAR["EV_TOTAL"]}</b> paradas y <b>{PAR["P0"]:.0f}</b> h estimadas (Tabla 1)</span>')
    subtitulo = "Inspección con alerta frente a preventivo fijo, comparadas por balance de horas"

st.markdown(
    f'<div class="banner"><h1>Tablero de decisión: mantenimiento de soldadoras MIG</h1>'
    f'<p>{subtitulo}</p><div class="chips">{chips}</div></div>',
    unsafe_allow_html=True,
)

MENU_DECISION = "Decisión"
MENU_CAUSAS = "Causas de parada"
MENU_SENS = "Qué pasaría si"
MENU_CAMPO = "Datos de campo"
MENU_ECU = "Cómo se calcula"

menu_seleccion = option_menu(
    menu_title=None,
    options=[MENU_DECISION, MENU_CAUSAS, MENU_SENS, MENU_CAMPO, MENU_ECU],
    icons=["speedometer2", "bar-chart-steps", "sliders", "cloud-check", "calculator"],
    orientation="horizontal",
    styles={
        "container": {"padding": "4px", "background-color": "#FFFFFF", "border": f"1px solid {LINE}", "border-radius": "6px"},
        "icon": {"color": TEAL, "font-size": "15px"},
        "nav-link": {"font-size": "13.5px", "text-align": "center", "margin": "0 2px", "--hover-color": "#EEF2F3", "border-radius": "4px"},
        "nav-link-selected": {"background-color": TEAL, "color": "#FFFFFF", "font-weight": "500"},
    },
)
st.write("")

# =========================================================
# VISTA 1: DECISIÓN
# =========================================================
if menu_seleccion == MENU_DECISION:
    panel_decision(res, d_pct, m_min, h_hora, delta_L, ROB_POS, ROB_TOT)

    st.markdown(f"#### {tx('Indicadores de', 'Indicadores de')} {NOMBRE_ESC[clave_esc]}")
    cumple = esc_actual["Dmec"] >= 95.0
    kpi_strip([
        (tx("Disponibilidad de las máquinas", "Disponibilidad mecánica (Dmec)"), f"{esc_actual['Dmec']:.2f}%",
         "Cumple la meta de 95 %" if cumple else "Por debajo de la meta de 95 %", "ok" if cumple else "bad"),
        (tx("Horas de parada no programada", "Paradas no programadas (Pᵢ)"), f"{esc_actual['P']:.1f} h",
         f"{esc_actual['P'] - PAR['P0']:+.1f} h frente a {tx('la situación actual', 'E0')}", "ok" if esc_actual["P"] < PAR["P0"] else ""),
        (tx("Horas de inspección y mantenimiento planificado", "Carga planificada (Hᵢ)"), f"{esc_actual['H']:.1f} h",
         tx("Inspecciones más intervenciones", "Inspección más intervención") if esc_actual["H"] > 0 else tx("Sin trabajo planificado", "Sin carga planificada"), ""),
        (tx("Horas totales perdidas", "Balance total (Lᵢ)"), f"{esc_actual['L']:.1f} h",
         f"{esc_actual['L'] - res['E0']['L']:+.1f} h frente a {tx('la situación actual', 'E0')}", "ok" if esc_actual["L"] < res["E0"]["L"] else "bad"),
    ])

    col_tabla, col_chart = st.columns([1.0, 1.25], gap="large")
    with col_tabla:
        st.markdown(f"#### Comparativa de políticas{ref('Tabla 2')}")
        c_p = tx("Paradas no programadas (h)", "Pᵢ (h)")
        c_h = tx("Inspección y mantenimiento planificado (h)", "Hᵢ (h)")
        c_d = tx("Disponibilidad (%)", "D mecánica (%)")
        c_l = tx("Horas totales perdidas (h)", "Lᵢ = Pᵢ + Hᵢ (h)")
        df_comp = pd.DataFrame([
            {"Escenario": NOMBRE_ESC[k], c_p: res[k]["P"], c_h: res[k]["H"], c_d: res[k]["Dmec"], c_l: res[k]["L"]}
            for k in ["E0", "E1", "E2"]
        ])
        st.dataframe(
            df_comp, use_container_width=True, hide_index=True,
            column_config={
                c_p: st.column_config.NumberColumn(format="%.1f"),
                c_h: st.column_config.NumberColumn(format="%.1f"),
                c_d: st.column_config.NumberColumn(format="%.2f"),
                c_l: st.column_config.NumberColumn(format="%.1f"),
            },
        )
        st.caption(tx("Las horas totales perdidas suman las paradas no programadas y el trabajo planificado.",
                      "Lᵢ es el total de horas comprometidas: paradas no programadas más carga planificada."))

        dP = res["E1"]["P"] - res["E2"]["P"]
        verbo = "evita" if dP >= 0 else "añade"
        st.markdown(
            f'<div class="bloque"><div class="tit">Cómo leer este resultado</div>'
            f'Frente al preventivo fijo, la inspección con alerta {verbo} {abs(dP):.1f} h de paradas no programadas, pero el trabajo planificado pasa de '
            f'{res["E1"]["H"]:.1f} h a {res["E2"]["H"]:.1f} h. Menos paradas no significa más horas productivas: '
            f'lo que decide es el total de horas perdidas.'
            f'<div style="margin-top:8px;color:{MUTED}">{tx("La disponibilidad solo cuenta paradas no programadas sobre un calendario supuesto; no incluye preparación de máquina ni otras pérdidas.", "La Dmec solo mide paradas no programadas sobre un calendario supuesto; no incluye preparación ni otras pérdidas.")}</div></div>',
            unsafe_allow_html=True,
        )

    with col_chart:
        st.markdown(f"#### {tx('De dónde salen las horas perdidas', 'Composición del balance de horas')}")
        nombres = [NOMBRE_ESC["E0"], NOMBRE_ESC["E1"], NOMBRE_ESC["E2"]]
        p_vals = [res[k]["P"] for k in ["E0", "E1", "E2"]]
        h_vals = [res[k]["H"] for k in ["E0", "E1", "E2"]]
        l_vals = [res[k]["L"] for k in ["E0", "E1", "E2"]]

        fig = go.Figure()
        fig.add_trace(go.Bar(name=tx("Paradas no programadas", "Paradas no programadas (Pᵢ)"), x=nombres, y=p_vals,
                             marker_color="#3E4D54", width=0.5,
                             text=[f"{v:.1f} h" for v in p_vals], textposition="inside",
                             textfont=dict(color="#FFFFFF", size=12)))
        fig.add_trace(go.Bar(name=tx("Inspección y mantenimiento planificado", "Carga planificada (Hᵢ)"), x=nombres, y=h_vals,
                             marker_color="#B7C3C9", width=0.5,
                             text=[f"{v:.1f} h" if v > 0 else "" for v in h_vals], textposition="inside",
                             textfont=dict(color=INK, size=12)))
        fig.add_trace(go.Scatter(x=nombres, y=l_vals, mode="text", showlegend=False,
                                 text=[f"<b>{tx('Total', 'L')} = {v:.1f} h</b>" for v in l_vals], textposition="top center",
                                 textfont=dict(size=13, color=INK)))
        fig.add_hline(y=res["E0"]["L"], line_dash="dot", line_color=STEEL,
                      annotation_text=tx("Situación actual", "Referencia E0"), annotation_position="bottom right",
                      annotation_font=dict(size=11, color=MUTED))
        fig.update_layout(**base_layout(400, barmode="stack",
                                        yaxis=dict(title="Horas-máquina", gridcolor="#E6EBED", zeroline=False,
                                                   range=[0, max(l_vals) * 1.2])))
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# VISTA 2: CAUSAS DE PARADA
# =========================================================
elif menu_seleccion == MENU_CAUSAS:
    st.subheader(tx("Por qué se paran las soldadoras", "Distribución referencial de paradas (Tabla 1)"))
    st.caption(f"Estimación de la jefatura de planta: {PAR['EV_TOTAL']} eventos y {PAR['P0']:.0f} h en T = 4,608 h-máquina.")

    pct = DF_T1.groupby(DF_T1["Política Objetivo"].str[:2])["Porcentaje (%)"].sum()
    pct_e1 = float(pct.get("E1", 0.0))
    pct_e2 = float(pct.get("E2", 0.0))
    pct_no = float(pct.get("No", 0.0))
    kpi_strip([
        (tx("Horas que ataca el preventivo fijo", "Horas atacables por E1"), f"{PAR['H_E1']:.0f} h", f"{pct_e1:.1f} % de las paradas (sin preventivo)", ""),
        (tx("Horas que ataca la inspección con alerta", "Horas atacables por E2"), f"{PAR['H_E2']:.0f} h", f"{pct_e2:.1f} % de las paradas (desgaste y lubricación)", ""),
        (tx("Horas que ninguna política ataca", "Sin intervención en el modelo"), f"{PAR['P0'] - PAR['H_E1'] - PAR['H_E2']:.0f} h", f"{pct_no:.1f} % de las paradas (otras causas)", ""),
    ])

    c1, c2 = st.columns([1.0, 1.4], gap="large")
    with c1:
        if es_gerencial:
            df_show = DF_T1.rename(columns={"Política Objetivo": "Política que la ataca", "Porcentaje (%)": "% del total"}).copy()
            df_show["Política que la ataca"] = df_show["Política que la ataca"].map({
                "E1 (Preventivo fijo)": "Preventivo fijo",
                "E2 (Inspección con alerta)": "Inspección con alerta",
                "No intervenido en modelo": "Ninguna"})
            cfg = {"Horas": st.column_config.NumberColumn(format="%.0f"),
                   "% del total": st.column_config.NumberColumn(format="%.1f")}
        else:
            df_show = DF_T1
            cfg = {"Horas": st.column_config.NumberColumn(format="%.0f"),
                   "Porcentaje (%)": st.column_config.NumberColumn(format="%.1f")}
        st.dataframe(df_show, use_container_width=True, hide_index=True, column_config=cfg)
        st.markdown(
            f'<div class="bloque"><div class="tit">Agrupación por política</div>'
            f'<div class="g"><span class="sw" style="background:{AMBER}"></span><span><b>{tx("Preventivo fijo", "E1, preventivo fijo")}:</b> sin preventivo, {PAR["EV_E1"]} eventos y {PAR["H_E1"]:.0f} h.</span></div>'
            f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span><b>{tx("Inspección con alerta", "E2, inspección con alerta")}:</b> desgaste (28 ev, 79 h) más lubricación (6 ev, 21 h), {PAR["EV_E2"]} eventos y {PAR["H_E2"]:.0f} h.</span></div>'
            f'<div class="g"><span class="sw" style="background:{STEEL}"></span><span><b>Sin intervención directa:</b> otras causas, 23 eventos y 74 h.</span></div>'
            f'</div>', unsafe_allow_html=True)

    with c2:
        df_p = DF_T1.sort_values("Horas", ascending=False).reset_index(drop=True)
        df_p["Acumulado (%)"] = df_p["Porcentaje (%)"].cumsum()
        color_pol = {"E1": AMBER, "E2": TEAL, "No": STEEL}
        colores = [color_pol[p[:2]] if p[:2] in color_pol else STEEL for p in df_p["Política Objetivo"]]

        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_p["Causa"], y=df_p["Horas"], marker_color=colores, name="Horas de parada", width=0.55,
                             text=df_p["Horas"].map(lambda x: f"{x:.0f} h"), textposition="outside", cliponaxis=False))
        fig.add_trace(go.Scatter(x=df_p["Causa"], y=df_p["Acumulado (%)"], name="% acumulado", yaxis="y2",
                                 mode="lines+markers", line=dict(color=INK, width=2),
                                 marker=dict(size=8, color=YELLOW, line=dict(width=1.5, color=INK))))
        fig.update_layout(**base_layout(400,
                                        yaxis=dict(title="Horas de parada", gridcolor="#E6EBED", zeroline=False, range=[0, 100]),
                                        yaxis2=dict(title="% acumulado", overlaying="y", side="right", range=[0, 110], showgrid=False)))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Color de las barras: ámbar para el preventivo fijo, verde azulado para la inspección con alerta, gris para causas sin intervención.")

    st.markdown(f"#### {tx('Qué es dato y qué es supuesto', 'Calidad de la evidencia')}")
    st.caption("Qué proviene de la empresa, qué es estimación de la jefatura y qué es supuesto de diseño. "
               "Una decisión que dependa de un supuesto debe confirmarse con medición en planta.")
    st.markdown(tabla_evidencia_html(), unsafe_allow_html=True)

# =========================================================
# VISTA 3: QUÉ PASARÍA SI (SENSIBILIDAD Y EQUILIBRIO)
# =========================================================
elif menu_seleccion == MENU_SENS:
    st.subheader(tx("¿Y si cambian los supuestos?", "Sensibilidad (Tabla 3) y punto de equilibrio m*"))

    kpi_strip([
        (tx("Máximo de minutos por inspección", "Inspección de equilibrio m*(d, h)"), f"{res['m_star']:.2f} min", f"Exacto: {res['m_star']:.4f} min por turno-máquina", ""),
        (tx("Detección mínima para llegar a 95 % de disponibilidad", "Detección mínima para Dmec ≥ 95%"), f"{res['d_meta_95']*100:.1f}%", f"Con T = {res['T']:,.1f} h", ""),
        (tx("Detección para igualar al preventivo fijo", "Detección para igualar la Dmec de E1"), f"{res['d_igual_E1']*100:.1f}%", f"Paradas de inspección = paradas de preventivo ({res['E1']['P']:.1f} h)", ""),
        (tx("En cuántos casos gana la inspección", "Robustez de E2" + ref("Tabla 3")), f"{ROB_POS} de {ROB_TOT}", tx("combinaciones de supuestos probadas", "combinaciones donde ΔL > 0"), ""),
    ])

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown(f"#### {tx('¿Cuánto cuesta cada minuto de inspección?', 'Curva de equilibrio L₂(m) frente a L₁')} (d = {d_pct}%, h = {h_hora:.1f} h)")
        m_grid = np.linspace(0, 12, 100)
        L2_grid = [calcular_modelo(d=d_pct / 100.0, m=v, h=h_hora, T=T_val)["E2"]["L"] for v in m_grid]
        L1_const = res["E1"]["L"]
        m_star = res["m_star"]

        fig = go.Figure()
        if m_star > 0:
            fig.add_vrect(x0=0, x1=min(m_star, 12), fillcolor=TEAL_MID, opacity=0.10, line_width=0,
                          annotation_text=tx("Conviene la inspección", "E2 conviene"), annotation_position="top left",
                          annotation_font=dict(size=11, color=TEAL))
        fig.add_trace(go.Scatter(x=m_grid, y=L2_grid, mode="lines",
                                 name=tx("Inspección con alerta", "L₂(m), inspección con alerta"),
                                 line=dict(color=TEAL, width=3)))
        fig.add_trace(go.Scatter(x=[0, 12], y=[L1_const, L1_const], mode="lines",
                                 name=tx(f"Preventivo fijo ({L1_const:.1f} h)", f"L₁, preventivo fijo ({L1_const:.1f} h)"),
                                 line=dict(color=AMBER, width=2.5, dash="dash")))
        if 0 <= m_star <= 12:
            fig.add_trace(go.Scatter(x=[m_star], y=[L1_const], mode="markers+text",
                                     name=tx(f"Máximo por inspección = {m_star:.2f} min", f"Equilibrio m* = {m_star:.2f} min"),
                                     marker=dict(size=13, color=YELLOW, symbol="diamond", line=dict(width=2, color=INK)),
                                     text=[tx(f"máximo {m_star:.2f} min", f"m* = {m_star:.2f} min")], textposition="top right"))
        if 0 <= m_min <= 12:
            L2_actual = res["E2"]["L"]
            fig.add_trace(go.Scatter(x=[m_min], y=[L2_actual], mode="markers",
                                     name=tx(f"Inspección actual = {m_min:.1f} min", f"Valor actual m = {m_min:.1f} min"),
                                     marker=dict(size=11, color="#FFFFFF", line=dict(width=2.5, color=INK))))
        if m_star <= 0:
            fig.add_annotation(text=tx("Con estos supuestos el preventivo fijo conviene con cualquier duración", "Con estos d y h, E1 conviene para cualquier m ≥ 0"),
                               xref="paper", yref="paper", x=0.01, y=0.98, showarrow=False,
                               font=dict(size=11, color=MUTED), xanchor="left")
        fig.update_layout(**base_layout(440,
                                        xaxis=dict(title=tx("Duración de cada inspección (min por soldadora y turno)", "Duración de inspección m (min por turno-máquina)"), showgrid=False, linecolor=LINE),
                                        yaxis=dict(title=tx("Horas totales perdidas (h)", "Balance total de horas Lᵢ (h)"), gridcolor="#E6EBED", zeroline=False)))
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown(f"#### {tx('Mapa de decisión: qué política conviene', 'Mapa de decisión: ΔL según d y m')} (h = {h_hora:.1f} h)")
        d_ejes = np.arange(0, 101, 5)
        m_ejes = np.arange(0, M_ESCALA + 0.01, 0.5)
        Z = [[calcular_modelo(d=dv / 100.0, m=mv, h=h_hora)["delta_L"] for dv in d_ejes] for mv in m_ejes]
        zmax = float(max(abs(np.min(Z)), abs(np.max(Z)))) or 1.0

        fig = go.Figure()
        fig.add_trace(go.Heatmap(
            x=d_ejes, y=m_ejes, z=Z, zmin=-zmax, zmax=zmax,
            colorscale=[[0.0, AMBER], [0.5, "#F3F5F5"], [1.0, TEAL]],
            colorbar=dict(title=tx("Horas a favor", "ΔL (h)"), thickness=12),
            hovertemplate=tx("Detección = %{x}%<br>Inspección = %{y} min<br>Horas a favor de la inspección = %{z:.1f} h<extra></extra>",
                             "d = %{x}%<br>m = %{y} min<br>ΔL = %{z:.1f} h<extra></extra>"),
        ))
        fig.add_trace(go.Contour(
            x=d_ejes, y=m_ejes, z=Z, showscale=False, hoverinfo="skip",
            contours=dict(start=0, end=0, size=1, coloring="none"),
            line=dict(color=INK, width=2),
        ))
        fig.add_trace(go.Scatter(x=[d_pct], y=[m_min], mode="markers", name=tx("Supuestos actuales", "Supuestos actuales"),
                                 marker=dict(size=13, color="#FFFFFF", line=dict(width=3, color=INK))))
        fig.update_layout(**base_layout(440, showlegend=False,
                                        xaxis=dict(title=tx("Detección de fallas (%)", "Fracción de detección d (%)"), showgrid=False, linecolor=LINE),
                                        yaxis=dict(title=tx("Duración de cada inspección (min)", "Inspección m (min por turno-máquina)"), showgrid=False, linecolor=LINE)))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Verde azulado: conviene la inspección con alerta. Ámbar: conviene el preventivo fijo. "
                   "La línea negra marca el equilibrio. El punto son los supuestos actuales.")

    col_c, col_d = st.columns([1.35, 1.0], gap="large")
    with col_c:
        st.markdown(f"#### {tx('Diferencia de horas totales según los supuestos', 'Sensibilidad de ΔL = L₁ − L₂ (horas)')}{ref('Tabla 3')}")
        st.caption(tx("Horas a favor de la inspección con alerta (verde azulado, positivo) o del preventivo fijo (ámbar, negativo).",
                      "Verde azulado: favorece E2. Ámbar: favorece E1."))
        ren = {"Detección d (%)": "Detección (%)", "Intervención h (h)": "Duración de la intervención (h)",
               "ΔL con m = 1 min (h)": "Con inspección de 1 min (h)",
               "ΔL con m = 2 min (h)": "Con inspección de 2 min (h)",
               "ΔL con m = 3 min (h)": "Con inspección de 3 min (h)"}
        df_t3_show = DF_T3.rename(columns=ren) if es_gerencial else DF_T3
        cols_show = [ren.get(c, c) for c in COLS_DL] if es_gerencial else COLS_DL

        def _color_dl(v):
            if v > 0:
                return f"background-color:#D8E8EA;color:{TEAL};font-weight:600"
            if v < 0:
                return "background-color:#FBEACB;color:#7A5200;font-weight:600"
            return ""

        sty = df_t3_show.style.format({c: "{:+.1f}" for c in cols_show})
        sty = (sty.map if hasattr(sty, "map") else sty.applymap)(_color_dl, subset=cols_show)
        st.dataframe(sty, use_container_width=True, hide_index=True)
        st.download_button("Descargar tabla (CSV)", DF_T3.to_csv(index=False).encode("utf-8"),
                           file_name="sensibilidad_inspeccion_vs_preventivo.csv", mime="text/csv")

    with col_d:
        st.markdown(f"#### {tx('¿Y si el calendario real tiene más o menos horas?', 'Sensibilidad del denominador T (E0)')}")
        P0 = PAR["P0"]
        c_var = tx("Variación", "Variación de T")
        c_tt = tx("Horas de operación supuestas", "T supuesto (h-máquina)")
        c_dm = tx("Disponibilidad actual (%)", "D mecánica de E0 (%)")
        df_t = pd.DataFrame([
            {c_var: lab, c_tt: f"{tv:,.1f}", c_dm: (tv - P0) / tv * 100.0}
            for lab, tv in [("−10%", T_REF * 0.9), ("Referencia", T_REF), ("+10%", T_REF * 1.1)]
        ])
        st.dataframe(df_t, use_container_width=True, hide_index=True,
                     column_config={c_dm: st.column_config.NumberColumn(format="%.2f")})
        st.caption("Con el calendario supuesto, la meta de 95 % queda muy cerca: una variación de ±10 % en las horas la cruza.")

# =========================================================
# VISTA 4: DATOS DE CAMPO
# =========================================================
elif menu_seleccion == MENU_CAMPO:
    st.subheader("Registro operativo de checklists LUP-01")
    c_info, c_btn = st.columns([3, 1])
    with c_info:
        st.write(
            "Los registros enviados por los operarios mediante el código QR se muestran aquí. "
            "Los supuestos del modelo (horas de operación, detección, duración de inspección e intervención) se mantienen aislados: "
            "estos registros aún no alimentan el cálculo."
        )
    with c_btn:
        st.link_button("Abrir formulario QR", URL_FORMS_DEFAULT, use_container_width=True)

    st.divider()
    if gs_conectado and not df_gs.empty:
        col_ts = next((c for c in df_gs.columns if str(c).strip().lower() in ("marca temporal", "timestamp", "fecha y hora")), None)
        ultimo = "Sin fecha"
        if col_ts:
            ts = pd.to_datetime(df_gs[col_ts], dayfirst=True, errors="coerce")
            if ts.notna().any():
                ultimo = ts.max().strftime("%d/%m/%Y")
        kpi_strip([
            ("Registros recibidos", f"{len(df_gs)}", "Conexión activa con Google Sheets", "ok"),
            ("Último registro", ultimo, "Según la marca temporal del formulario", ""),
            ("Campos por registro", f"{df_gs.shape[1]}", "Columnas de la hoja", ""),
        ])
        st.dataframe(df_gs, use_container_width=True)
        b1, b2, _ = st.columns([1, 1, 3])
        with b1:
            st.download_button("Descargar registros (CSV)", df_gs.to_csv(index=False).encode("utf-8"),
                               file_name="registros_LUP01.csv", mime="text/csv")
        with b2:
            if st.button("Actualizar registros"):
                st.cache_data.clear()
                st.rerun()
    elif gs_conectado:
        st.info("La hoja está conectada y aún no tiene registros desde planta. Envía la primera respuesta del formulario para verla aquí.")
    else:
        st.warning("No se pudo leer la hoja. Revisa que esté publicada como CSV y que la URL de la barra lateral sea correcta.")

    st.markdown("#### Qué falta medir para cerrar la validación en planta")
    st.markdown(
        f'<div class="bloque">'
        f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span><b>Duración real de cada inspección{tx("", " (m)")}:</b> minutos que cada soldadora queda fuera de servicio en cada chequeo. Se compara con {tx("el máximo", "m*")} de {res["m_star"]:.2f} min.</span></div>'
        f'<div class="g"><span class="sw" style="background:{TEAL_MID}"></span><span><b>Detección{tx("", " (d)")}:</b> qué alertas terminan en una intervención de mantenimiento.</span></div>'
        f'<div class="g"><span class="sw" style="background:{AMBER}"></span><span><b>Duración de cada intervención{tx("", " (h)")}:</b> horas que toma cada intervención, con preventivo fijo y con inspección.</span></div>'
        f'<div class="g"><span class="sw" style="background:{STEEL}"></span><span><b>Causas, acciones y resultados:</b> para verificar la concordancia entre el código y el monitoreo.</span></div>'
        f'</div>', unsafe_allow_html=True)

# =========================================================
# VISTA 5: CÓMO SE CALCULA
# =========================================================
elif menu_seleccion == MENU_ECU:
    st.subheader("Cómo se calcula")

    st.markdown(
        f'<div class="bloque"><div class="tit">En palabras</div>'
        f'<div class="g"><span class="sw" style="background:{INK}"></span><span><b>Horas totales perdidas</b> de cada política = paradas no programadas + horas de inspección y mantenimiento planificado.</span></div>'
        f'<div class="g"><span class="sw" style="background:{AMBER}"></span><span><b>Preventivo fijo:</b> 36 intervenciones (una cada 120 h por máquina) que evitan las 76 h atribuidas a la falta de preventivo.</span></div>'
        f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span><b>Inspección con alerta:</b> cada minuto de inspección por soldadora y turno consume 9.6 h en el periodo, y cada falla detectada se atiende con una intervención que evita su parada.</span></div>'
        f'<div class="g"><span class="sw" style="background:{YELLOW}"></span><span><b>Máximo por inspección:</b> la duración con la que ambas políticas pierden las mismas horas totales.</span></div>'
        f'</div>', unsafe_allow_html=True)
    if not es_gerencial:
        st.caption("Correspondencia con el artículo: Causas de parada = Tabla 1; Decisión = Tabla 2; Qué pasaría si = Tabla 3 y m*.")
    else:
        st.caption("Para cruzar con el artículo, cambia a la vista Técnica en la barra lateral.")

    def _ecuaciones():
        st.markdown(r"""
        **1. Calendario supuesto y disponibilidad mecánica:**
        $$T = 192 \times 8 \times 3 = 4,608\text{ h-máquina} \qquad N = 192 \times 3 = 576\text{ turnos-máquina}$$
        $$D_{\text{mec}, i} = \left(\frac{T - P_i}{T}\right) \times 100$$

        **2. Balance de horas por política ($L_i$):**
        $$L_i = P_i + H_i \qquad \Delta L = L_1 - L_2$$
        * **Escenario $E_0$ (Referencia):** $P_0 = 250\text{ h}$, $H_0 = 0\text{ h}$, $L_0 = 250\text{ h}$.
        * **Escenario $E_1$ (Preventivo fijo):** $3 \times \lfloor 1,536 / 120 \rfloor = 36\text{ intervenciones}$; $P_1 = 250 - 76 = 174\text{ h}$; $H_1 = 36h$; $L_1 = 174 + 36h$.
        * **Escenario $E_2$ (Inspección con alerta):** $P_2(d) = 250 - 100d$; $H_2(d,m,h) = \frac{576m}{60} + 34dh = 9.6m + 34dh$; $L_2 = 250 - 100d + 9.6m + 34dh$.

        **3. Ecuación de sensibilidad y punto de equilibrio ($m^*$):**
        $$\Delta L = 100d - 76 + (36 - 34d)h - \frac{576m}{60}$$
        $$m^*(d,h) = \frac{100d - 76 + (36 - 34d)h}{9.6}$$
        """)

    if es_gerencial:
        with st.expander("Ver las ecuaciones"):
            _ecuaciones()
    else:
        st.markdown("#### Formulación matemática")
        _ecuaciones()

    st.divider()
    st.subheader("Alcance del tablero")
    a1, a2 = st.columns(2, gap="large")
    with a1:
        st.markdown(
            f'<div class="bloque"><div class="tit">Lo que permite</div>'
            f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span>Comparar la situación actual, el preventivo fijo y la inspección con alerta con un balance de horas.</span></div>'
            f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span>{tx("Obtener el máximo de minutos por inspección y ver cuándo cambia la decisión.", "Obtener el umbral m* y ver cuándo cambia el signo de ΔL.")}</span></div>'
            f'<div class="g"><span class="sw" style="background:{TEAL}"></span><span>Distinguir datos estimados de supuestos de diseño.</span></div>'
            f'</div>', unsafe_allow_html=True)
    with a2:
        st.markdown(
            f'<div class="bloque"><div class="tit">Lo que no permite afirmar</div>'
            f'<div class="g"><span class="sw" style="background:{CORAL}"></span><span>Que la inspección sea efectiva ni que el modelo sea predictivo.</span></div>'
            f'<div class="g"><span class="sw" style="background:{CORAL}"></span><span>Que el balance de horas sea disponibilidad operativa.</span></div>'
            f'<div class="g"><span class="sw" style="background:{CORAL}"></span><span>Que aplique a otras empresas o a equipos individuales.</span></div>'
            f'</div>', unsafe_allow_html=True)

    st.divider()
    st.subheader("Informe ejecutivo en PDF")
    st.caption("Incluye el resultado para la decisión, los parámetros evaluados, la comparativa de escenarios y el alcance.")
    st.download_button(
        label="Descargar reporte analítico (PDF)",
        data=generar_reporte_pdf(res, escenario_sel, total_lup),
        file_name=f"Reporte_Mantenimiento_MIG_{clave_esc}.pdf",
        mime="application/pdf",
        key="pdf_pestana",
    )

st.markdown(
    '<div class="pie">Criterio analítico basado en agregados estimados por la jefatura de planta y en supuestos de diseño. '
    'No mide la efectividad de la inspección. Antes de adoptar la regla, confirma la duración de la inspección, la detección y la duración de las intervenciones con mediciones en planta.</div>',
    unsafe_allow_html=True,
)
