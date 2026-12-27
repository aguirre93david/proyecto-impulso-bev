"""
Módulo de Visualización Ejecutiva y Exportación para LinkedIn - Proyecto 'Impulso Coche Eléctrico España'
Generación de Infografía Vertical (1200x1500 px) y Gráficos de Respaldo en Alta Resolución (300 DPI).
"""

from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image

# Configuración de codificación de salida en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIR_TABLES = PROJECT_ROOT / "outputs" / "tables"
DIR_LINKEDIN = PROJECT_ROOT / "outputs" / "linkedin"
DIR_FIGURES = PROJECT_ROOT / "outputs" / "figures"

# Colores de la identidad visual ejecutiva
C_BG_HEADER = "#0F172A"      # Slate 900
C_CARD_BG = "#F8FAFC"        # Slate 50
C_CARD_BORDER = "#E2E8F0"    # Slate 200
C_BOX_BG = "#F1F5F9"         # Slate 100
C_BOX_BORDER = "#CBD5E1"     # Slate 300
C_PF = "#0D9488"             # Teal 600 (Persona Física / Particulares)
C_PJ = "#3B82F6"             # Blue 500 (Empresa No Renting / Jurídica)
C_RENTING = "#D97706"        # Amber 600 (Renting)
C_TEXT_DARK = "#0F172A"      # Dark text
C_TEXT_MUTED = "#64748B"     # Slate 500
C_TEXT_LIGHT = "#94A3B8"     # Slate 400


def cargar_datos_analiticos() -> dict[str, pd.DataFrame]:
    """Carga exclusivamente los CSV de outputs/tables/."""
    print("Cargando tablas analíticas desde outputs/tables/...")
    dfs = {
        "anual": pd.read_csv(DIR_TABLES / "01_serie_anual_titular_renting.csv", encoding="utf-8"),
        "mix": pd.read_csv(DIR_TABLES / "03_mix_tecnologico_por_titular.csv", encoding="utf-8"),
        "top": pd.read_csv(DIR_TABLES / "04_top_marcas_modelos_bev_por_titular.csv", encoding="utf-8"),
        "territorio": pd.read_csv(DIR_TABLES / "05_territorio_ccaa_provincias.csv", encoding="utf-8", keep_default_na=False),
        "hipotesis": pd.read_csv(DIR_TABLES / "06_contraste_hipotesis_h1_h6.csv", encoding="utf-8"),
    }
    return dfs


# =============================================================================
# 1. GENERACIÓN DE LA INFOGRAFÍA VERTICAL 1200x1500 PX
# =============================================================================

def generar_infografia_vertical(dfs: dict[str, pd.DataFrame]):
    """Genera la infografía vertical ejecutiva en 1200x1500 px (4:5)."""
    print("\nGenerando Infografía Vertical 1200x1500 px para LinkedIn...")
    ruta_infografia = DIR_LINKEDIN / "infografia_impulso_bev_espana_1200x1500.png"

    df_anual = dfs["anual"]
    df_mix = dfs["mix"]
    df_top = dfs["top"]

    # Crear figura de 12 x 15 pulgadas a 100 DPI = exactamente 1200 x 1500 píxeles
    fig = plt.figure(figsize=(12, 15), dpi=100, facecolor="#FFFFFF")

    # -------------------------------------------------------------------------
    # A. CABECERA (y: 0.910 a 1.000)
    # -------------------------------------------------------------------------
    ax_head = fig.add_axes([0, 0.910, 1, 0.090])
    ax_head.set_facecolor(C_BG_HEADER)
    ax_head.axis("off")

    ax_head.text(
        0.05, 0.64,
        "¿QUIÉN IMPULSA REALMENTE EL COCHE ELÉCTRICO EN ESPAÑA?",
        color="#FFFFFF", fontsize=18.5, fontweight="bold", va="center"
    )
    ax_head.text(
        0.05, 0.28,
        "Evolución del titular registral en turismos 100% eléctricos (BEV) nuevos · DGT MATRABA (Ene 2015 – 12 Nov 2026*)",
        color="#94A3B8", fontsize=11.0, va="center"
    )

    # -------------------------------------------------------------------------
    # B. FRANJA SUPERIOR: 3 TARJETAS KPI (y: 0.818 a 0.898)
    # -------------------------------------------------------------------------
    kpis = [
        {"val": "12,77 M", "lbl": "Turismos nuevos analizados", "sub": "Universo total DGT (2015–2026*)"},
        {"val": "440.287", "lbl": "Turismos BEV matriculados", "sub": "100% eléctricos de batería"},
        {"val": "68,2%", "lbl": "Cuota de particulares en BEV", "sub": "En 2026* (frente al 18,5% en 2016)"},
    ]

    card_w = 0.280
    gap = 0.030
    start_x = 0.050

    for i, kpi in enumerate(kpis):
        x = start_x + i * (card_w + gap)
        ax_kpi = fig.add_axes([x, 0.818, card_w, 0.078])
        ax_kpi.set_facecolor(C_CARD_BG)
        for spine in ax_kpi.spines.values():
            spine.set_color(C_CARD_BORDER)
            spine.set_linewidth(1.2)
        ax_kpi.set_xticks([])
        ax_kpi.set_yticks([])

        color_val = C_PF if i == 2 else C_TEXT_DARK
        ax_kpi.text(0.5, 0.68, kpi["val"], color=color_val, fontsize=20.5, fontweight="bold", ha="center", va="center")
        ax_kpi.text(0.5, 0.36, kpi["lbl"], color=C_TEXT_DARK, fontsize=9.2, fontweight="semibold", ha="center", va="center")
        ax_kpi.text(0.5, 0.16, kpi["sub"], color=C_TEXT_MUTED, fontsize=7.8, ha="center", va="center")

    # -------------------------------------------------------------------------
    # C. BLOQUE CENTRAL PROTAGONISTA: EL SORPASSO (y: 0.490 a 0.750)
    # -------------------------------------------------------------------------
    # Títulos del bloque central fuera de ejes para evitar cualquier solapamiento
    fig.text(
        0.050, 0.785,
        "EL SORPASSO: PENETRACIÓN BEV POR TIPO DE TITULAR (2015–2026*)",
        fontsize=12.2, fontweight="bold", color=C_TEXT_DARK
    )
    fig.text(
        0.050, 0.768,
        "Porcentaje de turismos 100% eléctricos sobre el total matriculado por cada colectivo · *2026 parcial al 12/11",
        fontsize=8.8, color=C_TEXT_MUTED
    )

    ax_line = fig.add_axes([0.075, 0.495, 0.875, 0.255])
    ax_line.set_facecolor("#FFFFFF")

    # Extraer serie 2015-2026
    serie_anios = df_anual[df_anual["periodo"].astype(str).str.match(r"^\d{4}$")].copy()
    anios = [int(p) for p in serie_anios["periodo"]]
    pen_pf = serie_anios["penetracion_bev_fisica_pct"].tolist()
    pen_pj = serie_anios["penetracion_bev_juridica_pct"].tolist()

    # Rejilla suave
    ax_line.grid(axis="y", color="#F1F5F9", linestyle="-", linewidth=1.2, zorder=1)
    ax_line.set_axisbelow(True)

    # Trazar líneas
    ax_line.plot(anios, pen_pf, color=C_PF, linewidth=3.5, marker="o", markersize=6.5, label="Particular (Persona Física)", zorder=4)
    ax_line.plot(anios, pen_pj, color=C_PJ, linewidth=2.8, marker="s", markersize=5.5, label="Empresa (Persona Jurídica)", zorder=3)

    # Relleno del área entre curvas a partir de 2022 para enfatizar el gap
    anios_np = np.array(anios)
    idx_cross = np.where(anios_np >= 2022)[0]
    ax_line.fill_between(
        anios_np[idx_cross],
        np.array(pen_pj)[idx_cross],
        np.array(pen_pf)[idx_cross],
        color=C_PF, alpha=0.12, zorder=2
    )

    # Destacar punto de inflexión 2022
    ax_line.scatter([2022], [4.09], color="#EF4444", s=90, zorder=5, edgecolor="#FFFFFF", linewidth=1.5)
    ax_line.annotate(
        "PUNTO DE INFLEXIÓN (2022)\nParticulares superan a Empresas\n(4,09% vs. 3,75%)",
        xy=(2022, 4.09), xytext=(2018.2, 7.8),
        arrowprops=dict(arrowstyle="->", color="#EF4444", lw=1.5, connectionstyle="arc3,rad=-0.2"),
        fontsize=8.2, fontweight="bold", color="#B91C1C",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF2F2", edgecolor="#FECACA", lw=1)
    )

    # Anotar valores finales en 2026*
    ax_line.annotate(
        "17,09%\n(Récord Particular)",
        xy=(2026, 17.09), xytext=(2024.8, 17.5),
        fontweight="bold", color=C_PF, fontsize=9.2, ha="right"
    )
    ax_line.annotate(
        "7,32%\n(Empresa)",
        xy=(2026, 7.32), xytext=(2024.8, 7.7),
        fontweight="bold", color=C_PJ, fontsize=9.2, ha="right"
    )

    # Anotación de la brecha en 2026*
    ax_line.annotate(
        "BRECHA: +9,77 pp\na favor del particular",
        xy=(2026, 12.2), xytext=(2023.0, 12.2),
        arrowprops=dict(arrowstyle="->", color=C_PF, lw=1.4),
        fontsize=8.8, fontweight="bold", color=C_PF,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDFA", edgecolor="#99F6E4", lw=1)
    )

    # Estilo de ejes
    ax_line.set_xlim(2014.5, 2026.5)
    ax_line.set_ylim(-0.5, 19.5)
    ax_line.set_xticks(anios)
    ax_line.set_xticklabels([f"'{str(a)[2:]}" if a != 2026 else "'26*" for a in anios], fontsize=9.2, color=C_TEXT_DARK)
    ax_line.set_yticks(range(0, 21, 5))
    ax_line.set_yticklabels([f"{y}%" for y in range(0, 21, 5)], fontsize=8.8, color=C_TEXT_MUTED)

    for spine in ["top", "right"]:
        ax_line.spines[spine].set_visible(False)
    ax_line.spines["left"].set_color(C_CARD_BORDER)
    ax_line.spines["bottom"].set_color(C_CARD_BORDER)

    ax_line.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=C_CARD_BORDER, fontsize=8.5)

    # -------------------------------------------------------------------------
    # D. BLOQUE INFERIOR: 2 COLUMNAS (y: 0.225 a 0.450)
    # -------------------------------------------------------------------------

    # --- COLUMNA IZQUIERDA: CONTRIBUCIÓN AL VOLUMEN BEV (x: 0.050 a 0.470) ---
    fig.text(
        0.050, 0.448,
        "CONTRIBUCIÓN AL VOLUMEN BEV (%)",
        fontsize=10.5, fontweight="bold", color=C_TEXT_DARK
    )
    fig.text(
        0.050, 0.433,
        "Renting cae del 38,7% al 10,4% · Particulares suben al 68,2%",
        fontsize=8.0, color=C_TEXT_MUTED
    )

    ax_bar = fig.add_axes([0.075, 0.245, 0.395, 0.165])
    ax_bar.set_facecolor("#FFFFFF")

    hitos = [2016, 2020, 2023, 2026]
    labels_hitos = ["2016", "2020", "2023", "2026*"]
    y_pos = np.arange(len(hitos))

    pct_pf_list = []
    pct_pj_list = []
    pct_r_list = []

    for y in hitos:
        sub = df_mix[df_mix["anio"] == y]
        tot_b = sub["bev_volumen"].sum()
        v_pf = sub[sub["perfil_titular_renting"] == "PARTICULAR_FISICA"]["bev_volumen"].sum()
        v_pj = sub[sub["perfil_titular_renting"] == "EMPRESA_NO_RENTING"]["bev_volumen"].sum()
        v_r = sub[sub["perfil_titular_renting"] == "RENTING_JURIDICA"]["bev_volumen"].sum()
        pct_pf_list.append((v_pf / tot_b) * 100)
        pct_pj_list.append((v_pj / tot_b) * 100)
        pct_r_list.append((v_r / tot_b) * 100)

    b_pf = ax_bar.barh(y_pos, pct_pf_list, color=C_PF, height=0.55, label="Particular", zorder=3)
    b_pj = ax_bar.barh(y_pos, pct_pj_list, left=pct_pf_list, color=C_PJ, height=0.55, label="Empresa", zorder=3)
    b_r = ax_bar.barh(y_pos, pct_r_list, left=np.array(pct_pf_list) + np.array(pct_pj_list), color=C_RENTING, height=0.55, label="Renting", zorder=3)

    # Anotar porcentajes dentro de las barras
    for idx in range(len(hitos)):
        p_pf = pct_pf_list[idx]
        ax_bar.text(p_pf / 2, idx, f"{p_pf:.1f}%", color="#FFFFFF", fontweight="bold", fontsize=7.8, va="center", ha="center")
        p_pj = pct_pj_list[idx]
        ax_bar.text(p_pf + p_pj / 2, idx, f"{p_pj:.1f}%", color="#FFFFFF", fontweight="bold", fontsize=7.8, va="center", ha="center")
        p_r = pct_r_list[idx]
        ax_bar.text(p_pf + p_pj + p_r / 2, idx, f"{p_r:.1f}%", color="#FFFFFF", fontweight="bold", fontsize=7.6, va="center", ha="center")

    ax_bar.set_yticks(y_pos)
    ax_bar.set_yticklabels(labels_hitos, fontsize=8.8, fontweight="bold", color=C_TEXT_DARK)
    ax_bar.set_xlim(0, 100)
    ax_bar.set_xticks(range(0, 101, 25))
    ax_bar.set_xticklabels([f"{x}%" for x in range(0, 101, 25)], fontsize=7.8, color=C_TEXT_MUTED)

    for spine in ["top", "right"]:
        ax_bar.spines[spine].set_visible(False)
    ax_bar.spines["left"].set_color(C_CARD_BORDER)
    ax_bar.spines["bottom"].set_color(C_CARD_BORDER)

    ax_bar.legend(loc="lower center", bbox_to_anchor=(0.5, -0.42), ncol=3, frameon=False, fontsize=7.5)

    # --- COLUMNA DERECHA: TOP 5 MODELOS BEV 2025-2026 (x: 0.530 a 0.950) ---
    fig.text(
        0.530, 0.448,
        "TOP 5 MODELOS BEV (2025–2026*)",
        fontsize=10.5, fontweight="bold", color=C_TEXT_DARK
    )
    fig.text(
        0.530, 0.433,
        "Tesla/BYD (Particulares) vs. Flotas SUV (Renting)",
        fontsize=8.0, color=C_TEXT_MUTED
    )

    ax_top = fig.add_axes([0.530, 0.230, 0.420, 0.185])
    ax_top.set_facecolor("#FFFFFF")
    ax_top.axis("off")

    # Sub-cabeceras de columnas
    ax_top.text(0.02, 0.96, "PARTICULARES (PF)", color=C_PF, fontweight="bold", fontsize=8.6)
    ax_top.text(0.53, 0.96, "FLOTAS / RENTING", color=C_RENTING, fontweight="bold", fontsize=8.6)

    top_pf_5 = [
        ("1. Tesla Model 3", "11,8% (17.270 uds)"),
        ("2. Tesla Model Y", "6,4% (9.304 uds)"),
        ("3. Kia EV3", "5,5% (8.005 uds)"),
        ("4. BYD Dolphin Surf", "5,0% (7.302 uds)"),
        ("5. BYD Atto 2", "4,1% (5.918 uds)"),
    ]

    top_r_5 = [
        ("1. Jeep Avenger", "6,9% (2.097 uds)"),
        ("2. Kia EV3", "4,9% (1.474 uds)"),
        ("3. Citroën e-C3", "4,4% (1.321 uds)"),
        ("4. Mercedes-Benz EQA", "4,1% (1.255 uds)"),
        ("5. Škoda Elroq", "3,7% (1.118 uds)"),
    ]

    y_start = 0.77
    y_step = 0.18
    for i in range(5):
        y_c = y_start - i * y_step
        # Particulares
        ax_top.text(0.02, y_c, top_pf_5[i][0], color=C_TEXT_DARK, fontsize=8.0, fontweight="semibold")
        ax_top.text(0.02, y_c - 0.07, top_pf_5[i][1], color=C_TEXT_MUTED, fontsize=7.2)

        # Renting
        ax_top.text(0.53, y_c, top_r_5[i][0], color=C_TEXT_DARK, fontsize=8.0, fontweight="semibold")
        ax_top.text(0.53, y_c - 0.07, top_r_5[i][1], color=C_TEXT_MUTED, fontsize=7.2)

    # Línea vertical divisoria entre las dos listas
    ax_top.plot([0.48, 0.48], [0.05, 0.95], color=C_CARD_BORDER, linewidth=1.0)

    # -------------------------------------------------------------------------
    # E. CAJA DE 3 CONCLUSIONES CLAVE (y: 0.078 a 0.185)
    # -------------------------------------------------------------------------
    ax_box = fig.add_axes([0.050, 0.078, 0.900, 0.112])
    ax_box.set_facecolor(C_BOX_BG)
    for spine in ax_box.spines.values():
        spine.set_color(C_BOX_BORDER)
        spine.set_linewidth(1.2)
    ax_box.set_xticks([])
    ax_box.set_yticks([])

    ax_box.text(
        0.025, 0.85,
        "CONCLUSIONES CLAVE DEL ANÁLISIS FORENSE DGT (2015–2026*)",
        fontsize=9.6, fontweight="bold", color=C_TEXT_DARK
    )

    p1 = "1. VUELCO HISTÓRICO HACIA EL PARTICULAR: Los hogares lideran hoy la electrificación con una penetración récord del 17,09% en 2026* (frente al 7,32% en empresas), concentrando el 68,2% de todos los BEV matriculados en España."
    p2 = "2. PARADOJA DEL RENTING: Pese a copar el 24,6% del mercado total de turismos, su aportación al BEV se ha desplomado del 38,7% (2016) al 10,4% (2026*), lastrado por la incertidumbre en valores residuales y derivando su demanda a híbridos enchufables (PHEV)."
    p3 = "3. POLARIZACIÓN DEL PRODUCTO: Los particulares eligen mayoritariamente marcas nativas eléctricas (Tesla acapara el 18,2% y BYD el 12,0% del canal particular), mientras el renting demanda SUVs compactos de grupos europeos tradicionales con cuotas contenidas."

    ax_box.text(0.025, 0.61, p1, fontsize=7.6, color=C_TEXT_DARK, wrap=True)
    ax_box.text(0.025, 0.38, p2, fontsize=7.6, color=C_TEXT_DARK, wrap=True)
    ax_box.text(0.025, 0.15, p3, fontsize=7.6, color=C_TEXT_DARK, wrap=True)

    # -------------------------------------------------------------------------
    # F. PIE METODOLÓGICO (y: 0.012 a 0.065)
    # -------------------------------------------------------------------------
    ax_foot = fig.add_axes([0.050, 0.010, 0.900, 0.058])
    ax_foot.axis("off")

    ax_foot.text(
        0.0, 0.75,
        "Metodología: Microdatos DGT MATRABA procesados en solo lectura (20.039.674 registros brutos). Universo de estudio: turismos nuevos matriculados en España (COD_TIPO=40, IND_NUEVO_USADO=N, CLAVE_TRAMITE=1) con titular identificado (12.769.125 vehículos; 440.287 BEV).",
        fontsize=7.2, color=C_TEXT_MUTED
    )
    ax_foot.text(
        0.0, 0.40,
        "Advertencia Metodológica: El titular registral (PF=D, PJ=X) identifica al propietario administrativo en tráfico. No equivale necesariamente al conductor o comprador económico final (parte de vehículos de empresa y renting son utilizados habitualmente por usuarios particulares).",
        fontsize=7.2, color=C_TEXT_MUTED
    )
    ax_foot.text(
        0.0, 0.05,
        "Fuente: Dirección General de Tráfico (DGT). *Periodo 2026 parcial con fecha de corte al 12 de noviembre de 2026.",
        fontsize=7.2, color=C_TEXT_LIGHT, fontweight="semibold"
    )

    # Guardar infografía asegurando dimensiones
    plt.savefig(ruta_infografia, dpi=100, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)

    # Verificación estricta de dimensiones con PIL
    img = Image.open(ruta_infografia)
    w, h = img.size
    print(f"Infografía generada en: {ruta_infografia}")
    print(f"Dimensiones de imagen verificadas: {w} x {h} px (DPI=100)")
    assert (w, h) == (1200, 1500), f"Dimensiones incorrectas: {w}x{h} != 1200x1500"
    print("VERIFICACIÓN EXITOSA: La imagen cumple exactamente con 1200 x 1500 px.")


# =============================================================================
# 2. GENERACIÓN DE GRÁFICOS DE RESPALDO EN ALTA RESOLUCIÓN (300 DPI)
# =============================================================================

def generar_figuras_respaldo(dfs: dict[str, pd.DataFrame]):
    """Genera las 6 figuras individuales de respaldo a 300 DPI en outputs/figures/."""
    print("\nGenerando figuras individuales de respaldo a 300 DPI en outputs/figures/...")

    df_anual = dfs["anual"]
    df_mix = dfs["mix"]
    df_top = dfs["top"]
    df_terr = dfs["territorio"]

    # -------------------------------------------------------------------------
    # FIG 01: Contribución Anual al Volumen BEV (2015-2026*)
    # -------------------------------------------------------------------------
    print("   * Guardando fig01_contribucion_anual_bev.png...")
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    anios_mix = sorted(df_mix["anio"].unique())
    data_pf, data_pj, data_r = [], [], []

    for a in anios_mix:
        sub = df_mix[df_mix["anio"] == a]
        tot_b = sub["bev_volumen"].sum()
        v_pf = sub[sub["perfil_titular_renting"] == "PARTICULAR_FISICA"]["bev_volumen"].sum()
        v_pj = sub[sub["perfil_titular_renting"] == "EMPRESA_NO_RENTING"]["bev_volumen"].sum()
        v_r = sub[sub["perfil_titular_renting"] == "RENTING_JURIDICA"]["bev_volumen"].sum()
        data_pf.append((v_pf / tot_b) * 100)
        data_pj.append((v_pj / tot_b) * 100)
        data_r.append((v_r / tot_b) * 100)

    x = np.arange(len(anios_mix))
    ax.bar(x, data_pf, color=C_PF, label="Particular (Persona Física)", width=0.65)
    ax.bar(x, data_pj, bottom=data_pf, color=C_PJ, label="Empresa (No Renting)", width=0.65)
    ax.bar(x, data_r, bottom=np.array(data_pf) + np.array(data_pj), color=C_RENTING, label="Renting (Persona Jurídica)", width=0.65)

    ax.set_title("Evolución de la Contribución al Total BEV en España (2015–2026*)", fontsize=13, fontweight="bold", pad=15)
    ax.set_ylabel("Porcentaje sobre el total BEV anual (%)", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([str(a) if a != 2026 else "2026*" for a in anios_mix], fontsize=9)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.7)
    ax.legend(loc="upper left", frameon=True)
    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig01_contribucion_anual_bev.png")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 02: Penetración BEV Particulares vs Empresas y Brecha
    # -------------------------------------------------------------------------
    print("   * Guardando fig02_penetracion_pf_vs_pj.png...")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), dpi=300, sharex=True, gridspec_kw={"height_ratios": [2.5, 1.2]})

    serie_anios = df_anual[df_anual["periodo"].astype(str).str.match(r"^\d{4}$")].copy()
    anios = [int(p) for p in serie_anios["periodo"]]
    pen_pf = serie_anios["penetracion_bev_fisica_pct"].tolist()
    pen_pj = serie_anios["penetracion_bev_juridica_pct"].tolist()
    brecha = serie_anios["brecha_penetracion_pp"].tolist()

    ax1.plot(anios, pen_pf, color=C_PF, marker="o", linewidth=2.8, label="Particular (Persona Física)")
    ax1.plot(anios, pen_pj, color=C_PJ, marker="s", linewidth=2.4, label="Empresa (Persona Jurídica)")
    ax1.scatter([2022], [4.09], color="#EF4444", s=70, zorder=5)
    ax1.set_title("Tasa de Penetración BEV por Tipo de Titular (2015–2026*)", fontsize=13, fontweight="bold")
    ax1.set_ylabel("Penetración BEV (%)", fontsize=10)
    ax1.grid(color="#E2E8F0", linestyle="--", alpha=0.7)
    ax1.legend(loc="upper left")

    colores_brecha = [C_PJ if b > 0 else C_PF for b in brecha]
    ax2.bar(anios, brecha, color=colores_brecha, width=0.6)
    ax2.axhline(0, color="#64748B", linewidth=1.0)
    ax2.set_ylabel("Brecha PJ - PF (pp)", fontsize=9)
    ax2.set_xlabel("Año de Proceso (*2026 corte 12/11)", fontsize=10)
    ax2.set_xticks(anios)
    ax2.set_xticklabels([str(a) if a != 2026 else "2026*" for a in anios], fontsize=9)
    ax2.grid(color="#E2E8F0", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig02_penetracion_pf_vs_pj.png")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 03: El Papel del Renting (Mercado Total vs BEV)
    # -------------------------------------------------------------------------
    print("   * Guardando fig03_papel_del_renting.png...")
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    cuota_r_mercado = (serie_anios["total_renting"] / serie_anios["total_matriculaciones"]) * 100
    cuota_r_bev = serie_anios["cuota_renting_en_bev_pct"]

    ax.plot(anios, cuota_r_mercado, color="#64748B", marker="^", linewidth=2.2, linestyle="--", label="Cuota Renting en Total Mercado")
    ax.plot(anios, cuota_r_bev, color=C_RENTING, marker="o", linewidth=2.8, label="Cuota Renting en Parque BEV")
    ax.fill_between(anios, cuota_r_mercado, cuota_r_bev, color=C_RENTING, alpha=0.15)
    ax.set_title("La Paradoja del Renting: Peso en Mercado General vs. Cuota en BEV (2015–2026*)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Porcentaje (%)", fontsize=10)
    ax.set_xticks(anios)
    ax.set_xticklabels([str(a) if a != 2026 else "2026*" for a in anios], fontsize=9)
    ax.grid(color="#E2E8F0", linestyle="--", alpha=0.7)
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig03_papel_del_renting.png")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 04: Mix Tecnológico por Perfil en el Periodo Reciente
    # -------------------------------------------------------------------------
    print("   * Guardando fig04_mix_tecnologico_perfiles.png...")
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    # Agrupar 2025-2026
    sub_mix_rec = df_mix[df_mix["anio"].isin([2025, 2026])].groupby("perfil_titular_renting").sum(numeric_only=True).reset_index()

    labels_perf = ["Particular (PF)", "Empresa No Renting", "Renting (PJ)"]
    cods_perf = ["PARTICULAR_FISICA", "EMPRESA_NO_RENTING", "RENTING_JURIDICA"]

    bev_pcts, phev_pcts, hev_pcts, comb_pcts = [], [], [], []
    for c in cods_perf:
        r = sub_mix_rec[sub_mix_rec["perfil_titular_renting"] == c].iloc[0]
        tot = r["total_matriculaciones"]
        bev_pcts.append((r["bev_volumen"] / tot) * 100)
        phev_pcts.append((r["phev_volumen"] / tot) * 100)
        hev_pcts.append((r["hev_volumen"] / tot) * 100)
        comb_pcts.append(((r["gasolina_volumen"] + r["diesel_volumen"]) / tot) * 100)

    y_pos = np.arange(len(labels_perf))
    ax.barh(y_pos, bev_pcts, color=C_PF, label="BEV (100% Eléctrico)", height=0.5)
    ax.barh(y_pos, phev_pcts, left=bev_pcts, color="#06B6D4", label="PHEV (Híbrido Enchufable)", height=0.5)
    ax.barh(y_pos, hev_pcts, left=np.array(bev_pcts) + np.array(phev_pcts), color="#84CC16", label="HEV (Híbrido No Enchufable)", height=0.5)
    ax.barh(y_pos, comb_pcts, left=np.array(bev_pcts) + np.array(phev_pcts) + np.array(hev_pcts), color="#64748B", label="Combustión (Gasolina/Diésel)", height=0.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels_perf, fontsize=10, fontweight="bold")
    ax.set_xlabel("Mix Tecnológico (%)", fontsize=10)
    ax.set_title("Distribución Tecnológica por Perfil de Titular (2025–2026*)", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=4, frameon=False, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig04_mix_tecnologico_perfiles.png")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 05: Top Modelos BEV Particulares vs Renting (2025-2026*)
    # -------------------------------------------------------------------------
    print("   * Guardando fig05_top_modelos_bev_perfiles.png...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6), dpi=300)

    top_pf = df_top[(df_top["periodo"] == "RECIENTE_2025_2026") & (df_top["perfil_titular"] == "FISICA") & (df_top["tipo_entidad"] == "MODELO")].head(8)
    top_r = df_top[(df_top["periodo"] == "RECIENTE_2025_2026") & (df_top["perfil_titular"] == "RENTING") & (df_top["tipo_entidad"] == "MODELO")].head(8)

    y1 = np.arange(len(top_pf))
    ax1.barh(y1, top_pf["matriculaciones_bev"], color=C_PF, height=0.6)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(top_pf["entidad_nombre"], fontsize=9)
    ax1.invert_yaxis()
    ax1.set_title("Top Modelos BEV en Particulares (PF)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Unidades BEV (2025–2026*)", fontsize=9)
    ax1.grid(axis="x", color="#E2E8F0", linestyle="--")

    y2 = np.arange(len(top_r))
    ax2.barh(y2, top_r["matriculaciones_bev"], color=C_RENTING, height=0.6)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(top_r["entidad_nombre"], fontsize=9)
    ax2.invert_yaxis()
    ax2.set_title("Top Modelos BEV en Renting", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Unidades BEV (2025–2026*)", fontsize=9)
    ax2.grid(axis="x", color="#E2E8F0", linestyle="--")

    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig05_top_modelos_bev_perfiles.png")
    plt.close()

    # -------------------------------------------------------------------------
    # FIG 06: Ranking de CC.AA. por Penetración BEV en Particulares (PF)
    # -------------------------------------------------------------------------
    print("   * Guardando fig06_ranking_ccaa_penetracion_pf.png...")
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)

    ccaa = df_terr.groupby("ccaa_nombre").agg({
        "total_fisica": "sum",
        "bev_fisica": "sum"
    }).reset_index()
    ccaa["pen_pf"] = (ccaa["bev_fisica"] / ccaa["total_fisica"]) * 100
    ccaa = ccaa[~ccaa["ccaa_nombre"].isin(["Ceuta", "Melilla"])].sort_values(by="pen_pf", ascending=True)

    y_c = np.arange(len(ccaa))
    colores_c = [C_PF if c == "Comunidad Foral de Navarra" else ("#0284C7" if c == "Comunidad de Madrid" else "#94A3B8") for c in ccaa["ccaa_nombre"]]
    bars = ax.barh(y_c, ccaa["pen_pf"], color=colores_c, height=0.65)

    ax.set_yticks(y_c)
    ax.set_yticklabels(ccaa["ccaa_nombre"], fontsize=9.5)
    ax.set_xlabel("Penetración BEV en Particulares (%)", fontsize=10)
    ax.set_title("Ranking Autonómico de Penetración BEV en Particulares (2015–2026*)", fontsize=12, fontweight="bold")
    ax.grid(axis="x", color="#E2E8F0", linestyle="--", alpha=0.7)

    # Anotar valores en las barras
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.1, bar.get_y() + bar.get_height() / 2, f"{w:.2f}%", va="center", fontsize=8.5, color=C_TEXT_DARK, fontweight="semibold")

    ax.set_xlim(0, max(ccaa["pen_pf"]) + 1.2)
    plt.tight_layout()
    plt.savefig(DIR_FIGURES / "fig06_ranking_ccaa_penetracion_pf.png")
    plt.close()

    print("Todas las figuras de respaldo exportadas exitosamente en outputs/figures/.")


def main():
    dfs = cargar_datos_analiticos()
    generar_infografia_vertical(dfs)
    generar_figuras_respaldo(dfs)
    print("\nProceso de visualizaciones para LinkedIn finalizado con éxito.")


if __name__ == "__main__":
    main()
