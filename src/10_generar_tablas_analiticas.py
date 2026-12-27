"""
Módulo de Generación de Tablas Analíticas y Modelo Semántico Power BI - Proyecto 'Impulso Coche Eléctrico España'
Fases 6 y 7: Exportación de tablas analíticas reproducibles y modelo estrella para Power BI.
"""

from __future__ import annotations
import os
import sys
import re
import csv
import time
import datetime
from pathlib import Path
import importlib
import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# Asegurar salida UTF-8 en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")
PROJECT_ROOT = config_module.PROJECT_ROOT
DIR_DATA_PROCESSED = config_module.DIR_DATA_PROCESSED
DIR_OUTPUTS_TABLES = config_module.DIR_OUTPUTS_TABLES
DIR_CONFIG = config_module.DIR_CONFIG

ARCHIVO_PARQUET = DIR_DATA_PROCESSED / "matriculaciones_matraba.parquet"
CSV_PROVINCIAS = DIR_CONFIG / "provincias_ccaa.csv"
DIR_POWERBI_DATA = PROJECT_ROOT / "powerbi" / "data"


# =============================================================================
# 1. NORMALIZADOR CANÓNICO DE MARCA Y MODELO
# =============================================================================

def normalizar_marca_modelo(marca: str | None, modelo: str | None) -> tuple[str, str]:
    """
    Normaliza marcas y modelos brutos de ITV a denominaciones canónicas limpias:
    - Agrupa variantes como 'BMW I' -> 'BMW', 'MERCEDES...' -> 'MERCEDES-BENZ'
    - Elimina prefijos redundantes (ej. 'TOYOTA BZ4X' -> 'BZ4X', 'NUEVO CITROEN...' -> 'E-C3')
    - Unifica acabados comerciales (ej. 'KONA, KAUAI' -> 'KONA', 'EQA 250+' -> 'EQA')
    - Mantiene modelos diferenciados cuando son técnicamente distintos (ej. 'DOLPHIN SURF' vs 'DOLPHIN')
    """
    m = (marca or "").strip().upper()
    mod = (modelo or "").strip().upper()

    # Normalización de marcas
    if m in ("BMW I", "BMW-I"):
        m = "BMW"
    elif "MERCEDES" in m:
        m = "MERCEDES-BENZ"
    elif "ALFA" in m:
        m = "ALFA ROMEO"
    elif "CITRO" in m:
        m = "CITROEN"

    # Limpieza de caracteres extraños / ITV en modelo
    mod = re.sub(r"[\xc0-\xff]", "E", mod)
    mod = re.sub(r"[^A-Z0-9#\+\-\s]", "", mod)

    # Eliminar prefijos redundantes de marca
    if mod.startswith(m + " "):
        mod = mod[len(m) + 1:].strip()
    for pref in ("BYD ", "NUEVO ", "CITROEN ", "NISSAN ", "RENAULT ", "PEUGEOT ", "VOLVO "):
        if mod.startswith(pref):
            mod = mod[len(pref):].strip()

    # Unificaciones específicas de familias y modelos
    if "KONA" in mod:
        mod = "KONA"
    elif "LEAF" in mod:
        mod = "LEAF"
    elif "ZOE" in mod:
        mod = "ZOE"
    elif "SPRING" in mod:
        mod = "SPRING"
    elif "500" in mod:
        mod = "500"
    elif "MG4" in mod:
        mod = "MG4"
    elif "BZ4X" in mod:
        mod = "BZ4X"
    elif "C-HR" in mod or "CHR" in mod:
        mod = "C-HR"
    elif "RENAULT 5" in mod or "5 E-TECH" in mod:
        mod = "RENAULT 5 E-TECH"
    elif "MEGANE" in mod:
        mod = "MEGANE E-TECH"
    elif "DOLPHIN SURF" in mod:
        mod = "DOLPHIN SURF"
    elif "DOLPHIN" in mod:
        mod = "DOLPHIN"
    elif "ATTO 2" in mod:
        mod = "ATTO 2"
    elif "ATTO 3" in mod:
        mod = "ATTO 3"
    elif "SEALION 7" in mod:
        mod = "SEALION 7"
    elif "SEAL U" in mod:
        mod = "SEAL U"
    elif "SEAL" in mod:
        mod = "SEAL"
    elif "E-C4" in mod or "EC4" in mod:
        mod = "E-C4"
    elif "E-C3" in mod or "EC3" in mod:
        mod = "E-C3"
    elif "E-2008" in mod or "2008" in mod:
        mod = "E-2008"
    elif "E-208" in mod or "208" in mod:
        mod = "E-208"
    elif "EQA" in mod:
        mod = "EQA"
    elif "EQB" in mod:
        mod = "EQB"
    elif "EQC" in mod:
        mod = "EQC"
    elif "EQE" in mod:
        mod = "EQE"
    elif "EQS" in mod:
        mod = "EQS"
    elif "CLA" in mod:
        mod = "CLA"
    elif "ID.3" in mod or "ID3" in mod:
        mod = "ID.3"
    elif "ID.4" in mod or "ID4" in mod:
        mod = "ID.4"
    elif "ID.5" in mod or "ID5" in mod:
        mod = "ID.5"
    elif "ID.7" in mod or "ID7" in mod:
        mod = "ID.7"
    elif "ID.BUZZ" in mod or "IDBUZZ" in mod:
        mod = "ID.BUZZ"
    elif "IX1" in mod:
        mod = "IX1"
    elif "IX2" in mod:
        mod = "IX2"
    elif "IX3" in mod:
        mod = "IX3"
    elif mod in ("IX", "IX "):
        mod = "IX"
    elif "I4" in mod:
        mod = "I4"
    elif "I5" in mod:
        mod = "I5"
    elif "I7" in mod:
        mod = "I7"
    elif "I3" in mod:
        mod = "I3"
    elif "ELROQ" in mod:
        mod = "ELROQ"
    elif "ENYAQ" in mod:
        mod = "ENYAQ"
    elif "FORTWO" in mod:
        mod = "FORTWO"
    elif "FORFOUR" in mod:
        mod = "FORFOUR"
    elif "EX30" in mod:
        mod = "EX30"
    elif "XC40" in mod or "EX40" in mod:
        mod = "EX40 / XC40"
    elif "C40" in mod or "EC40" in mod:
        mod = "EC40 / C40"
    elif "TAVASCAN" in mod:
        mod = "TAVASCAN"
    elif "BORN" in mod:
        mod = "BORN"
    elif "OMODA 5" in mod or "OMODA5" in mod:
        mod = "OMODA 5"
    elif "POLESTAR 2" in mod:
        mod = "POLESTAR 2"
    elif "POLESTAR 3" in mod:
        mod = "POLESTAR 3"
    elif "POLESTAR 4" in mod:
        mod = "POLESTAR 4"
    elif "MUSTANG MACH-E" in mod or "MACH-E" in mod:
        mod = "MUSTANG MACH-E"
    elif "EXPLORER" in mod:
        mod = "EXPLORER"
    elif "CAPRI" in mod:
        mod = "CAPRI"
    elif "COOPER" in mod:
        mod = "COOPER"
    elif "ACEMAN" in mod:
        mod = "ACEMAN"
    elif "COUNTRYMAN" in mod:
        mod = "COUNTRYMAN"
    elif "INSTER" in mod:
        mod = "INSTER"
    elif "IONIQ 5" in mod:
        mod = "IONIQ 5"
    elif "IONIQ 6" in mod:
        mod = "IONIQ 6"
    elif "EV3" in mod:
        mod = "EV3"
    elif "EV6" in mod:
        mod = "EV6"
    elif "EV9" in mod:
        mod = "EV9"
    elif "EV2" in mod:
        mod = "EV2"
    elif "NIRO" in mod:
        mod = "NIRO"
    elif "AVENGER" in mod:
        mod = "AVENGER"
    elif "S05" in mod:
        mod = "S05"
    elif "S07" in mod:
        mod = "S07"
    elif "T03" in mod:
        mod = "T03"
    elif "B10" in mod:
        mod = "B10"
    elif "C10" in mod:
        mod = "C10"

    return m, mod


# =============================================================================
# 2. GENERADOR PRINCIPAL DE TABLAS ANALÍTICAS
# =============================================================================

def generar_tablas_analiticas():
    """Ejecuta la consolidación y cálculo de todas las tablas analíticas y el modelo Power BI."""
    t0 = time.time()
    DIR_OUTPUTS_TABLES.mkdir(parents=True, exist_ok=True)
    DIR_POWERBI_DATA.mkdir(parents=True, exist_ok=True)

    print("=" * 90)
    print("FASE 6 Y 7: GENERACIÓN DE TABLAS ANALÍTICAS Y MODELO POWER BI")
    print(f"Parquet Origen  : {ARCHIVO_PARQUET}")
    print(f"Destino Tablas  : {DIR_OUTPUTS_TABLES}")
    print(f"Destino Power BI: {DIR_POWERBI_DATA}")
    print("=" * 90)

    con = duckdb.connect()
    tabla = f"read_parquet('{str(ARCHIVO_PARQUET).replace('\\', '/')}')"

    # Registrar función de Python en DuckDB para marcas y modelos canónicos
    con.create_function("canonizar_marca", lambda m, mod: normalizar_marca_modelo(m, mod)[0], ["VARCHAR", "VARCHAR"], "VARCHAR")
    con.create_function("canonizar_modelo", lambda m, mod: normalizar_marca_modelo(m, mod)[1], ["VARCHAR", "VARCHAR"], "VARCHAR")

    # -------------------------------------------------------------------------
    # TABLA 1: 01_serie_anual_titular_renting.csv
    # -------------------------------------------------------------------------
    print("\n1. Generando 01_serie_anual_titular_renting.csv...", end="", flush=True)
    q1 = f"""
    SELECT 
        CAST(YEAR(fec_proceso) AS VARCHAR) AS periodo,
        COUNT(*) AS total_matriculaciones,
        COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END) AS total_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END) AS total_juridica,
        COUNT(CASE WHEN es_renting = 'S' THEN 1 END) AS total_renting,
        COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev,
        COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_juridica,
        COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_renting,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS penetracion_bev_global_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0), 2) AS penetracion_bev_fisica_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0), 2) AS penetracion_bev_juridica_pct,
        ROUND((COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0)) -
              (COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0)), 2) AS brecha_penetracion_pp,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_fisica_al_bev_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_juridica_al_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS cuota_renting_en_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN es_renting = 'S' THEN 1 END), 0), 2) AS penetracion_bev_en_renting_pct
    FROM {tabla}
    WHERE es_universo_estudio AND YEAR(fec_proceso) >= 2015
    GROUP BY YEAR(fec_proceso)
    ORDER BY YEAR(fec_proceso)
    """
    df_serie_anual = con.execute(q1).fetchdf()

    # Fila Resumen: 2015-2025 Cerrado
    q1_cerrado = f"""
    SELECT 
        '2015-2025 (Cerrado)' AS periodo,
        COUNT(*) AS total_matriculaciones,
        COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END) AS total_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END) AS total_juridica,
        COUNT(CASE WHEN es_renting = 'S' THEN 1 END) AS total_renting,
        COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev,
        COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_juridica,
        COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_renting,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS penetracion_bev_global_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0), 2) AS penetracion_bev_fisica_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0), 2) AS penetracion_bev_juridica_pct,
        ROUND((COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0)) -
              (COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0)), 2) AS brecha_penetracion_pp,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_fisica_al_bev_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_juridica_al_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS cuota_renting_en_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN es_renting = 'S' THEN 1 END), 0), 2) AS penetracion_bev_en_renting_pct
    FROM {tabla}
    WHERE es_universo_estudio AND YEAR(fec_proceso) BETWEEN 2015 AND 2025
    """
    df_cerrado = con.execute(q1_cerrado).fetchdf()

    # Filas Comparativas: Ene-Oct 2025 vs Ene-Oct 2026
    q1_ene_oct = f"""
    SELECT 
        CAST(YEAR(fec_proceso) AS VARCHAR) || ' Ene-Oct (Comparable)' AS periodo,
        COUNT(*) AS total_matriculaciones,
        COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END) AS total_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END) AS total_juridica,
        COUNT(CASE WHEN es_renting = 'S' THEN 1 END) AS total_renting,
        COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev,
        COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_juridica,
        COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_renting,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS penetracion_bev_global_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0), 2) AS penetracion_bev_fisica_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0), 2) AS penetracion_bev_juridica_pct,
        ROUND((COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0)) -
              (COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0)), 2) AS brecha_penetracion_pp,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_fisica_al_bev_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_juridica_al_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS cuota_renting_en_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN es_renting = 'S' THEN 1 END), 0), 2) AS penetracion_bev_en_renting_pct
    FROM {tabla}
    WHERE es_universo_estudio AND MONTH(fec_proceso) <= 10 AND YEAR(fec_proceso) IN (2025, 2026)
    GROUP BY YEAR(fec_proceso)
    ORDER BY YEAR(fec_proceso)
    """
    df_ene_oct = con.execute(q1_ene_oct).fetchdf()

    # Filas Comparativas: Ene-Nov 2025 vs Ene-Nov 2026 (Cierre oficial Noviembre)
    q1_ene_nov = f"""
    SELECT 
        CAST(YEAR(fec_proceso) AS VARCHAR) || ' Ene-Nov (Comparable)' AS periodo,
        COUNT(*) AS total_matriculaciones,
        COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END) AS total_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END) AS total_juridica,
        COUNT(CASE WHEN es_renting = 'S' THEN 1 END) AS total_renting,
        COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev,
        COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_fisica,
        COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_juridica,
        COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_renting,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS penetracion_bev_global_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0), 2) AS penetracion_bev_fisica_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0), 2) AS penetracion_bev_juridica_pct,
        ROUND((COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END), 0)) -
              (COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
               NULLIF(COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END), 0)), 2) AS brecha_penetracion_pp,
        ROUND(COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_fisica_al_bev_pct,
        ROUND(COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS contribucion_juridica_al_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END), 0), 2) AS cuota_renting_en_bev_pct,
        ROUND(COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN es_renting = 'S' THEN 1 END), 0), 2) AS penetracion_bev_en_renting_pct
    FROM {tabla}
    WHERE es_universo_estudio AND MONTH(fec_proceso) <= 11 AND YEAR(fec_proceso) IN (2025, 2026)
    GROUP BY YEAR(fec_proceso)
    ORDER BY YEAR(fec_proceso)
    """
    df_ene_nov = con.execute(q1_ene_nov).fetchdf()

    # Consolidar Tabla 1
    tabla_01 = pd.concat([df_serie_anual, df_cerrado, df_ene_oct, df_ene_nov], ignore_index=True)
    tabla_01.to_csv(DIR_OUTPUTS_TABLES / "01_serie_anual_titular_renting.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLA 2: 02_serie_mensual_2015_2026.csv
    # -------------------------------------------------------------------------
    print("2. Generando 02_serie_mensual_2015_2026.csv...", end="", flush=True)
    q2 = f"""
    SELECT 
        YEAR(fec_proceso) AS anio,
        MONTH(fec_proceso) AS mes,
        STRFTIME(fec_proceso, '%Y-%m') AS anio_mes,
        (MONTH(fec_proceso) <= 10) AS es_ventana_comparable_ene_oct,
        (MONTH(fec_proceso) <= 11) AS es_ventana_comparable_ene_nov,
        titular_tipo,
        es_renting,
        tecnologia_grupo,
        COUNT(*) AS matriculaciones
    FROM {tabla}
    WHERE es_universo_estudio
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8
    ORDER BY 1, 2, 6, 7, 8
    """
    tabla_02 = con.execute(q2).fetchdf()
    tabla_02.to_csv(DIR_OUTPUTS_TABLES / "02_serie_mensual_2015_2026.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLA 3: 03_mix_tecnologico_por_titular.csv
    # -------------------------------------------------------------------------
    print("3. Generando 03_mix_tecnologico_por_titular.csv...", end="", flush=True)
    q3 = f"""
    WITH perfiles AS (
        SELECT 
            YEAR(fec_proceso) AS anio,
            CASE 
                WHEN titular_tipo = 'FISICA' THEN 'PARTICULAR_FISICA'
                WHEN titular_tipo = 'JURIDICA' AND es_renting = 'N' THEN 'EMPRESA_NO_RENTING'
                WHEN titular_tipo = 'JURIDICA' AND es_renting = 'S' THEN 'RENTING_JURIDICA'
                ELSE 'OTROS'
            END AS perfil_titular_renting,
            tecnologia_grupo
        FROM {tabla}
        WHERE es_universo_estudio AND YEAR(fec_proceso) >= 2015
    )
    SELECT 
        anio,
        perfil_titular_renting,
        COUNT(*) AS total_matriculaciones,
        COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS bev_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS bev_pct,
        COUNT(CASE WHEN tecnologia_grupo = 'PHEV' THEN 1 END) AS phev_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'PHEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS phev_pct,
        COUNT(CASE WHEN tecnologia_grupo = 'HEV' THEN 1 END) AS hev_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'HEV' THEN 1 END) * 100.0 / COUNT(*), 2) AS hev_pct,
        COUNT(CASE WHEN tecnologia_grupo = 'GASOLINA' THEN 1 END) AS gasolina_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'GASOLINA' THEN 1 END) * 100.0 / COUNT(*), 2) AS gasolina_pct,
        COUNT(CASE WHEN tecnologia_grupo = 'DIESEL' THEN 1 END) AS diesel_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'DIESEL' THEN 1 END) * 100.0 / COUNT(*), 2) AS diesel_pct,
        COUNT(CASE WHEN tecnologia_grupo = 'GAS_GLP_GNC_GNL' THEN 1 END) AS gas_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo = 'GAS_GLP_GNC_GNL' THEN 1 END) * 100.0 / COUNT(*), 2) AS gas_pct,
        COUNT(CASE WHEN tecnologia_grupo IN ('REEV', 'HIDROGENO', 'OTROS_SIN_CLASIFICAR', 'ELECTRICO_SIN_CAT') THEN 1 END) AS otros_volumen,
        ROUND(COUNT(CASE WHEN tecnologia_grupo IN ('REEV', 'HIDROGENO', 'OTROS_SIN_CLASIFICAR', 'ELECTRICO_SIN_CAT') THEN 1 END) * 100.0 / COUNT(*), 2) AS otros_pct
    FROM perfiles
    GROUP BY 1, 2
    ORDER BY 1, 2
    """
    tabla_03 = con.execute(q3).fetchdf()
    tabla_03.to_csv(DIR_OUTPUTS_TABLES / "03_mix_tecnologico_por_titular.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLA 4: 04_top_marcas_modelos_bev_por_titular.csv
    # -------------------------------------------------------------------------
    print("4. Generando 04_top_marcas_modelos_bev_por_titular.csv...", end="", flush=True)
    # Extraer marcas y modelos canonizados para el conjunto BEV
    q_bev_records = f"""
    SELECT 
        YEAR(fec_proceso) AS anio,
        titular_tipo,
        es_renting,
        canonizar_marca(marca_itv, modelo_itv) AS marca_canonica,
        canonizar_modelo(marca_itv, modelo_itv) AS modelo_canonico
    FROM {tabla}
    WHERE es_universo_estudio AND tecnologia_grupo = 'BEV'
    """
    df_bev_raw = con.execute(q_bev_records).fetchdf()

    filas_top = []

    periodos_dict = {
        "HISTORICO_2015_2026": df_bev_raw,
        "RECIENTE_2025_2026": df_bev_raw[df_bev_raw["anio"].isin([2025, 2026])]
    }

    perfiles_dict = {
        "TOTAL": lambda df: df,
        "FISICA": lambda df: df[df["titular_tipo"] == "FISICA"],
        "JURIDICA": lambda df: df[df["titular_tipo"] == "JURIDICA"],
        "RENTING": lambda df: df[df["es_renting"] == "S"]
    }

    for p_nombre, p_df in periodos_dict.items():
        for perf_nombre, perf_filter in perfiles_dict.items():
            sub_df = perf_filter(p_df)
            total_perf_bev = len(sub_df)
            if total_perf_bev == 0:
                continue

            # Top 15 Marcas
            top_m = sub_df["marca_canonica"].value_counts().head(15).reset_index()
            top_m.columns = ["entidad_nombre", "matriculaciones_bev"]
            top_m["tipo_entidad"] = "MARCA"

            # Top 15 Modelos
            sub_df_modelos = sub_df["marca_canonica"] + " " + sub_df["modelo_canonico"]
            top_mod = sub_df_modelos.value_counts().head(15).reset_index()
            top_mod.columns = ["entidad_nombre", "matriculaciones_bev"]
            top_mod["tipo_entidad"] = "MODELO"

            for df_ent in (top_m, top_mod):
                df_ent["periodo"] = p_nombre
                df_ent["perfil_titular"] = perf_nombre
                df_ent["ranking"] = range(1, len(df_ent) + 1)
                df_ent["cuota_dentro_del_perfil_pct"] = (df_ent["matriculaciones_bev"] * 100.0 / total_perf_bev).round(2)
                filas_top.append(df_ent)

    tabla_04 = pd.concat(filas_top, ignore_index=True)
    tabla_04 = tabla_04[["periodo", "perfil_titular", "tipo_entidad", "ranking", "entidad_nombre", "matriculaciones_bev", "cuota_dentro_del_perfil_pct"]]
    tabla_04.to_csv(DIR_OUTPUTS_TABLES / "04_top_marcas_modelos_bev_por_titular.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLA 5: 05_territorio_ccaa_provincias.csv
    # -------------------------------------------------------------------------
    print("5. Generando 05_territorio_ccaa_provincias.csv...", end="", flush=True)
    q5 = f"""
    WITH prov_agg AS (
        SELECT 
            cod_provincia_veh AS cod_provincia,
            COUNT(*) AS total_matriculaciones,
            COUNT(CASE WHEN titular_tipo = 'FISICA' THEN 1 END) AS total_fisica,
            COUNT(CASE WHEN titular_tipo = 'JURIDICA' THEN 1 END) AS total_juridica,
            COUNT(CASE WHEN es_renting = 'S' THEN 1 END) AS total_renting,
            COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS bev_total,
            COUNT(CASE WHEN titular_tipo = 'FISICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_fisica,
            COUNT(CASE WHEN titular_tipo = 'JURIDICA' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_juridica,
            COUNT(CASE WHEN es_renting = 'S' AND tecnologia_grupo = 'BEV' THEN 1 END) AS bev_renting
        FROM {tabla}
        WHERE es_universo_estudio
        GROUP BY 1
    )
    SELECT 
        p.cod_provincia,
        COALESCE(c.provincia_nombre, p.cod_provincia) AS provincia_nombre,
        COALESCE(c.ccaa_nombre, 'Desconocido') AS ccaa_nombre,
        p.total_matriculaciones,
        p.total_fisica,
        p.total_juridica,
        p.total_renting,
        ROUND(p.total_renting * 100.0 / (SELECT SUM(total_renting) FROM prov_agg), 2) AS peso_renting_nacional_pct,
        (p.cod_provincia = 'M' OR p.total_juridica * 100.0 / p.total_matriculaciones > 50.0) AS es_sesgo_flotas_ivtm,
        p.bev_total,
        p.bev_fisica,
        p.bev_juridica,
        p.bev_renting,
        ROUND(p.bev_total * 100.0 / p.total_matriculaciones, 2) AS penetracion_bev_total_pct,
        ROUND(p.bev_fisica * 100.0 / NULLIF(p.total_fisica, 0), 2) AS penetracion_bev_fisica_pct,
        ROUND(p.bev_juridica * 100.0 / NULLIF(p.total_juridica, 0), 2) AS penetracion_bev_juridica_pct
    FROM prov_agg p
    LEFT JOIN read_csv_auto('{str(CSV_PROVINCIAS).replace('\\', '/')}') c
        ON p.cod_provincia = c.cod_provincia
    ORDER BY p.total_matriculaciones DESC
    """
    tabla_05 = con.execute(q5).fetchdf()
    tabla_05.to_csv(DIR_OUTPUTS_TABLES / "05_territorio_ccaa_provincias.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLA 6: 06_contraste_hipotesis_h1_h6.csv (calculada dinámicamente)
    # -------------------------------------------------------------------------
    print("6. Generando 06_contraste_hipotesis_h1_h6.csv...", end="", flush=True)
    r_2015 = tabla_01[tabla_01["periodo"] == "2015"].iloc[0]
    r_2016 = tabla_01[tabla_01["periodo"] == "2016"].iloc[0]
    r_2021 = tabla_01[tabla_01["periodo"] == "2021"].iloc[0]
    r_2023 = tabla_01[tabla_01["periodo"] == "2023"].iloc[0]
    r_2024 = tabla_01[tabla_01["periodo"] == "2024"].iloc[0]
    r_2025 = tabla_01[tabla_01["periodo"] == "2025"].iloc[0]
    r_2026 = tabla_01[tabla_01["periodo"] == "2026"].iloc[0]

    anual_todos = tabla_01[tabla_01["periodo"].astype(str).str.match(r"^\d{4}$")]
    tot_univ = int(tabla_05["total_matriculaciones"].sum())
    tot_rent = int(tabla_05["total_renting"].sum())
    tot_bev = int(tabla_05["bev_total"].sum())
    tot_bev_rent = int(tabla_05["bev_renting"].sum())
    cuota_rent_merc = tot_rent * 100.0 / tot_univ
    cuota_rent_bev = tot_bev_rent * 100.0 / tot_bev

    m26_pf = tabla_03[(tabla_03["anio"] == 2026) & (tabla_03["perfil_titular_renting"] == "PARTICULAR_FISICA")].iloc[0]
    m26_pj = tabla_03[(tabla_03["anio"] == 2026) & (tabla_03["perfil_titular_renting"] == "EMPRESA_NO_RENTING")].iloc[0]
    m26_re = tabla_03[(tabla_03["anio"] == 2026) & (tabla_03["perfil_titular_renting"] == "RENTING_JURIDICA")].iloc[0]

    top5_pf = tabla_04[(tabla_04["periodo"] == "RECIENTE_2025_2026") & (tabla_04["perfil_titular"] == "FISICA") & (tabla_04["tipo_entidad"] == "MODELO")].head(5)["entidad_nombre"].tolist()
    top5_re = tabla_04[(tabla_04["periodo"] == "RECIENTE_2025_2026") & (tabla_04["perfil_titular"] == "RENTING") & (tabla_04["tipo_entidad"] == "MODELO")].head(5)["entidad_nombre"].tolist()
    top5_pf_str = ", ".join(f"{i+1}º {m}" for i, m in enumerate(top5_pf))
    top5_re_str = ", ".join(f"{i+1}º {m}" for i, m in enumerate(top5_re))

    hipotesis_data = [
        {
            "hipotesis_id": "H1",
            "enunciado": "La penetración BEV ha sido históricamente superior entre personas jurídicas.",
            "metrica_clave": "Penetración BEV PJ (%) vs. Penetración BEV PF (%)",
            "valor_historico_o_inicial": f"2015: PJ = {r_2015['penetracion_bev_juridica_pct']:.2f}% vs PF = {r_2015['penetracion_bev_fisica_pct']:.2f}% (Brecha: {r_2015['brecha_penetracion_pp']:+.2f} pp a favor de PJ)",
            "valor_reciente_o_final": f"2026 (Ene-Nov): PJ = {r_2026['penetracion_bev_juridica_pct']:.2f}% vs PF = {r_2026['penetracion_bev_fisica_pct']:.2f}% (Brecha: {r_2026['brecha_penetracion_pp']:+.2f} pp a favor de PF)",
            "evidencia_numerica": f"En 2015-2021 las PJ tuvieron mayor penetración (hasta {r_2021['brecha_penetracion_pp']:+.2f} pp en 2021). Desde 2022 los particulares lideran: 2023 ({-r_2023['brecha_penetracion_pp']:+.2f} pp PF), 2024 ({-r_2024['brecha_penetracion_pp']:+.2f} pp PF), 2025 ({-r_2025['brecha_penetracion_pp']:+.2f} pp PF), 2026 ({-r_2026['brecha_penetracion_pp']:+.2f} pp PF).",
            "veredicto": "CONFIRMADA HISTORICAMENTE, PERO INVERTIDA EN LA MADUREZ DEL MERCADO",
            "interpretacion_analitica": f"Las empresas lideraron la penetración inicial cuando el coste y la incertidumbre eran elevados. Al abaratar precios y ampliar oferta, el consumidor particular alcanza en 2026 una penetración BEV de {r_2026['penetracion_bev_fisica_pct']:.2f}% frente al {r_2026['penetracion_bev_juridica_pct']:.2f}% corporativo."
        },
        {
            "hipotesis_id": "H2",
            "enunciado": "Las personas físicas han ganado progresivamente peso en las matriculaciones BEV.",
            "metrica_clave": "Contribución de Personas Físicas al total BEV (%)",
            "valor_historico_o_inicial": f"2015: {r_2015['contribucion_fisica_al_bev_pct']:.2f}% ({int(r_2015['bev_fisica']):,} de {int(r_2015['total_bev']):,} BEV) | 2016: {r_2016['contribucion_fisica_al_bev_pct']:.2f}%",
            "valor_reciente_o_final": f"2025: {r_2025['contribucion_fisica_al_bev_pct']:.2f}% ({int(r_2025['bev_fisica']):,} de {int(r_2025['total_bev']):,}) | 2026: {r_2026['contribucion_fisica_al_bev_pct']:.2f}% ({int(r_2026['bev_fisica']):,} de {int(r_2026['total_bev']):,})",
            "evidencia_numerica": f"El peso del particular aumentó en {r_2026['contribucion_fisica_al_bev_pct'] - r_2016['contribucion_fisica_al_bev_pct']:+.2f} pp desde 2016, pasando de menos de 1 de cada 5 BEV a cerca de 7 de cada 10 BEV matriculados en 2026.",
            "veredicto": "CONFIRMADA ROTUNDAMENTE",
            "interpretacion_analitica": "El comprador particular es hoy el auténtico motor de volumen de la transición eléctrica pura en España frente al canal corporativo."
        },
        {
            "hipotesis_id": "H3",
            "enunciado": "El renting desempeña un papel relevante en la expansión del BEV.",
            "metrica_clave": "Cuota de Renting dentro de BEV (%) vs Cuota de Renting en Mercado Total (%)",
            "valor_historico_o_inicial": f"2016: {r_2016['cuota_renting_en_bev_pct']:.2f}% de los BEV eran de renting ({int(r_2016['bev_renting']):,} de {int(r_2016['total_bev']):,})",
            "valor_reciente_o_final": f"2026: {r_2026['cuota_renting_en_bev_pct']:.2f}% de los BEV son de renting ({int(r_2026['bev_renting']):,} de {int(r_2026['total_bev']):,})",
            "evidencia_numerica": f"En el mercado total, el renting absorbe el {cuota_rent_merc:.2f}% ({tot_rent:,} coches). En BEV acumulado, absorbe el {cuota_rent_bev:.2f}% ({tot_bev_rent:,} coches). En 2026 la penetración BEV en renting es del {r_2026['penetracion_bev_en_renting_pct']:.2f}% frente al {r_2026['penetracion_bev_fisica_pct']:.2f}% del particular.",
            "veredicto": "CONFIRMADA EN FASE PIONERA, PERO REZAGADA EN LA ACTUALIDAD",
            "interpretacion_analitica": "El renting asumió el riesgo tecnológico en 2016-2018. Sin embargo, su peso en BEV ha descendido por la cautela ante el valor residual y la mayor preferencia de las flotas por híbridos enchufables (PHEV)."
        },
        {
            "hipotesis_id": "H4",
            "enunciado": "Empresas y particulares presentan distribuciones tecnológicas diferentes.",
            "metrica_clave": "Mix Tecnológico (%) por Perfil de Titular y Renting",
            "valor_historico_o_inicial": "Histórico: Particulares con fuerte peso gasolina/HEV; flotas tradicionalmente diésel.",
            "valor_reciente_o_final": f"2026: Particulares BEV = {m26_pf['bev_pct']:.2f}% (PHEV {m26_pf['phev_pct']:.2f}%, HEV {m26_pf['hev_pct']:.2f}%) vs Empresas no renting BEV = {m26_pj['bev_pct']:.2f}% (PHEV {m26_pj['phev_pct']:.2f}%) vs Renting BEV = {m26_re['bev_pct']:.2f}% (HEV {m26_re['hev_pct']:.2f}%, PHEV {m26_re['phev_pct']:.2f}%).",
            "evidencia_numerica": f"En 2026, los particulares suman {m26_pf['bev_pct'] + m26_pf['phev_pct']:.2f}% en enchufables (BEV+PHEV) liderados por el BEV puro ({m26_pf['bev_pct']:.2f}%), mientras el renting concentra {m26_re['hev_pct']:.2f}% en HEV y {m26_re['gasolina_pct'] + m26_re['diesel_pct']:.2f}% en combustión (solo {m26_re['bev_pct']:.2f}% BEV).",
            "veredicto": "CONFIRMADA",
            "interpretacion_analitica": "Existe una divergencia estratégica estructural: el particular lidera la transición hacia el eléctrico puro (BEV) manteniendo fuerte adopción HEV/PHEV, mientras el renting se refugia mayoritariamente en híbridos no enchufables (HEV) y motores térmicos."
        },
        {
            "hipotesis_id": "H5",
            "enunciado": "Las marcas y modelos líderes varían según el perfil del titular.",
            "metrica_clave": "Top 5 Modelos BEV en Particulares vs. Empresas vs. Renting",
            "valor_historico_o_inicial": "Histórico: Renault Zoe y Nissan Leaf dominaban flotas en el primer ciclo.",
            "valor_reciente_o_final": f"2025-2026 Particulares: {top5_pf_str}. Renting: {top5_re_str}.",
            "evidencia_numerica": "En particulares triunfan modelos con máxima relación autonomía/precio (Tesla Model 3/Y, Kia EV3, BYD). En renting y empresas predominan SUVs compactos de grupos tradicionales y premium europeos.",
            "veredicto": "CONFIRMADA",
            "interpretacion_analitica": "El canal particular responde con agilidad a la llegada de vehículos competitivos en precio/autonomía, mientras el renting opera con carteras corporativas negociadas por cuota."
        },
        {
            "hipotesis_id": "H6",
            "enunciado": "La brecha de penetración BEV entre personas físicas y jurídicas evoluciona con la madurez del mercado.",
            "metrica_clave": "Evolución de Brecha = Penetración PJ (%) - Penetración PF (%) (puntos porcentuales)",
            "valor_historico_o_inicial": f"2015: {r_2015['brecha_penetracion_pp']:+.2f} pp | 2021: {r_2021['brecha_penetracion_pp']:+.2f} pp (PJ por encima de PF)",
            "valor_reciente_o_final": f"2023: {r_2023['brecha_penetracion_pp']:+.2f} pp | 2024: {r_2024['brecha_penetracion_pp']:+.2f} pp | 2025: {r_2025['brecha_penetracion_pp']:+.2f} pp | 2026: {r_2026['brecha_penetracion_pp']:+.2f} pp (PF por encima de PJ)",
            "evidencia_numerica": f"La brecha no es constante. Se mantuvo a favor de personas jurídicas durante 2015-2021, cruzó a territorio negativo en 2022 y en 2026 alcanza {r_2026['brecha_penetracion_pp']:.2f} puntos porcentuales.",
            "veredicto": "CONFIRMADA",
            "interpretacion_analitica": "La inversión de la brecha refleja el paso de un mercado de 'early adopters' corporativos a una adopción masiva impulsada por el hogar español."
        }
    ]
    tabla_06 = pd.DataFrame(hipotesis_data)
    tabla_06.to_csv(DIR_OUTPUTS_TABLES / "06_contraste_hipotesis_h1_h6.csv", index=False, encoding="utf-8")
    print(" OK")

    # -------------------------------------------------------------------------
    # TABLAS MODELO ESTRELLA POWER BI EN powerbi/data/
    # -------------------------------------------------------------------------
    print("\n7. Exportando Modelo Estrella para Power BI Desktop en powerbi/data/...", flush=True)

    # A. DimFecha.parquet
    print("   * DimFecha.parquet...", end="", flush=True)
    q_dim_fecha = f"""
    WITH fechas_raw AS (
        SELECT DISTINCT fec_proceso AS Fecha
        FROM {tabla}
        WHERE es_universo_estudio AND fec_proceso IS NOT NULL
    )
    SELECT 
        Fecha,
        YEAR(Fecha) AS Anio,
        MONTH(Fecha) AS Mes,
        CASE MONTH(Fecha)
            WHEN 1 THEN 'Enero' WHEN 2 THEN 'Febrero' WHEN 3 THEN 'Marzo'
            WHEN 4 THEN 'Abril' WHEN 5 THEN 'Mayo' WHEN 6 THEN 'Junio'
            WHEN 7 THEN 'Julio' WHEN 8 THEN 'Agosto' WHEN 9 THEN 'Septiembre'
            WHEN 10 THEN 'Octubre' WHEN 11 THEN 'Noviembre' WHEN 12 THEN 'Diciembre'
        END AS MesNombre,
        STRFTIME(Fecha, '%Y-%m') AS AnioMes,
        QUARTER(Fecha) AS Trimestre,
        'T' || CAST(QUARTER(Fecha) AS VARCHAR) AS TrimestreNombre,
        STRFTIME(Fecha, '%Y') || '-T' || CAST(QUARTER(Fecha) AS VARCHAR) AS AnioTrimestre,
        (MONTH(Fecha) <= 10) AS EsVentanaComparableEneOct,
        (MONTH(Fecha) <= 11) AS EsVentanaComparableEneNov
    FROM fechas_raw
    ORDER BY Fecha
    """
    dim_fecha = con.execute(q_dim_fecha).fetchdf()
    dim_fecha.to_parquet(DIR_POWERBI_DATA / "DimFecha.parquet", index=False, compression="zstd")
    print(f" OK ({len(dim_fecha):,} fechas)")

    # B. DimTitular.parquet
    print("   * DimTitular.parquet...", end="", flush=True)
    dim_titular_data = [
        {"titular_tipo": "FISICA", "es_renting": "N", "CanalTitular": "Particular (Persona Física)", "EsPersonaFisica": True, "EsRenting": False},
        {"titular_tipo": "FISICA", "es_renting": "S", "CanalTitular": "Renting Particular (Residual)", "EsPersonaFisica": True, "EsRenting": True},
        {"titular_tipo": "JURIDICA", "es_renting": "N", "CanalTitular": "Empresa (Compra Directa)", "EsPersonaFisica": False, "EsRenting": False},
        {"titular_tipo": "JURIDICA", "es_renting": "S", "CanalTitular": "Renting (Persona Jurídica)", "EsPersonaFisica": False, "EsRenting": True},
    ]
    dim_titular = pd.DataFrame(dim_titular_data)
    dim_titular.to_parquet(DIR_POWERBI_DATA / "DimTitular.parquet", index=False, compression="zstd")
    print(f" OK ({len(dim_titular)} categorías)")

    # C. DimTecnologia.parquet
    print("   * DimTecnologia.parquet...", end="", flush=True)
    dim_tec_data = [
        {"tecnologia_grupo": "BEV", "NombreTecnologia": "Eléctrico de Batería (BEV)", "TipoElectrificacion": "100% Eléctrico", "EsBEV": True, "EsElectrificado": True, "EtiquetaDGT": "CERO"},
        {"tecnologia_grupo": "PHEV", "NombreTecnologia": "Híbrido Enchufable (PHEV)", "TipoElectrificacion": "Híbrido Enchufable", "EsBEV": False, "EsElectrificado": True, "EtiquetaDGT": "CERO"},
        {"tecnologia_grupo": "REEV", "NombreTecnologia": "Eléctrico de Rango Extendido (REEV)", "TipoElectrificacion": "100% Eléctrico", "EsBEV": False, "EsElectrificado": True, "EtiquetaDGT": "CERO"},
        {"tecnologia_grupo": "HEV", "NombreTecnologia": "Híbrido No Enchufable (HEV)", "TipoElectrificacion": "Híbrido Convencional", "EsBEV": False, "EsElectrificado": True, "EtiquetaDGT": "ECO"},
        {"tecnologia_grupo": "GAS_GLP_GNC_GNL", "NombreTecnologia": "Gas (GLP / GNC / GNL)", "TipoElectrificacion": "Combustible Alternativo", "EsBEV": False, "EsElectrificado": False, "EtiquetaDGT": "ECO"},
        {"tecnologia_grupo": "GASOLINA", "NombreTecnologia": "Gasolina Convencional", "TipoElectrificacion": "Combustión", "EsBEV": False, "EsElectrificado": False, "EtiquetaDGT": "C"},
        {"tecnologia_grupo": "DIESEL", "NombreTecnologia": "Diésel Convencional", "TipoElectrificacion": "Combustión", "EsBEV": False, "EsElectrificado": False, "EtiquetaDGT": "C"},
        {"tecnologia_grupo": "HIDROGENO", "NombreTecnologia": "Pila de Combustible Hidrógeno (FCEV)", "TipoElectrificacion": "Cero Emisiones", "EsBEV": False, "EsElectrificado": True, "EtiquetaDGT": "CERO"},
        {"tecnologia_grupo": "OTROS_SIN_CLASIFICAR", "NombreTecnologia": "Otros / Sin Clasificar", "TipoElectrificacion": "Otros", "EsBEV": False, "EsElectrificado": False, "EtiquetaDGT": "DESCONOCIDA"},
    ]
    dim_tec = pd.DataFrame(dim_tec_data)
    dim_tec.to_parquet(DIR_POWERBI_DATA / "DimTecnologia.parquet", index=False, compression="zstd")
    print(f" OK ({len(dim_tec)} tecnologías)")

    # D. DimTerritorio.parquet
    print("   * DimTerritorio.parquet...", end="", flush=True)
    df_prov_csv = pd.read_csv(CSV_PROVINCIAS, encoding="utf-8")
    df_prov_csv["EsMadrid"] = df_prov_csv["cod_provincia"] == "M"
    df_prov_csv["EsCanarias"] = df_prov_csv["ccaa_nombre"] == "Canarias"
    df_prov_csv["EsBaleares"] = df_prov_csv["ccaa_nombre"] == "Illes Balears"
    df_prov_csv.to_parquet(DIR_POWERBI_DATA / "DimTerritorio.parquet", index=False, compression="zstd")
    print(f" OK ({len(df_prov_csv)} provincias/CCAA)")

    # E. DimVehiculoTop.parquet
    print("   * DimVehiculoTop.parquet...", end="", flush=True)
    # Identificar modelos y marcas top BEV para enriquecer la dimensión
    top_marcas_set = set(tabla_04[tabla_04["tipo_entidad"] == "MARCA"]["entidad_nombre"])
    top_modelos_set = set(tabla_04[tabla_04["tipo_entidad"] == "MODELO"]["entidad_nombre"])

    q_dim_vehiculo = f"""
    WITH distinct_raw AS (
        SELECT DISTINCT marca_itv, modelo_itv
        FROM {tabla}
        WHERE es_universo_estudio
    )
    SELECT DISTINCT
        canonizar_marca(marca_itv, modelo_itv) AS marca_canonica,
        canonizar_modelo(marca_itv, modelo_itv) AS modelo_canonico
    FROM distinct_raw
    ORDER BY 1, 2
    """
    dim_vehiculo = con.execute(q_dim_vehiculo).fetchdf()
    dim_vehiculo["EsMarcaTopBEV"] = dim_vehiculo["marca_canonica"].isin(top_marcas_set)
    dim_vehiculo["EsModeloTopBEV"] = (dim_vehiculo["marca_canonica"] + " " + dim_vehiculo["modelo_canonico"]).isin(top_modelos_set)
    dim_vehiculo.to_parquet(DIR_POWERBI_DATA / "DimVehiculoTop.parquet", index=False, compression="zstd")
    print(f" OK ({len(dim_vehiculo):,} vehículos únicos)")

    # F. FactMatriculaciones.parquet
    print("   * FactMatriculaciones.parquet (Agregada y Optimizada para Power BI)...", end="", flush=True)
    q_fact = f"""
    WITH agg_raw AS (
        SELECT 
            fec_proceso AS Fecha,
            cod_provincia_veh AS cod_provincia,
            titular_tipo,
            es_renting,
            tecnologia_grupo,
            marca_itv,
            modelo_itv,
            COUNT(*) AS matriculaciones,
            COALESCE(SUM(CASE WHEN autonomia_electrica_km > 0 THEN autonomia_electrica_km END), 0) AS autonomia_electrica_km_suma,
            COUNT(CASE WHEN autonomia_electrica_km > 0 THEN 1 END) AS matriculaciones_con_autonomia,
            COALESCE(SUM(CASE WHEN kw_itv > 0 THEN kw_itv END), 0.0) AS kw_itv_suma,
            COUNT(CASE WHEN kw_itv > 0 THEN 1 END) AS matriculaciones_con_kw,
            COALESCE(SUM(CASE WHEN consumo_wh_km > 0 THEN consumo_wh_km END), 0) AS consumo_wh_km_suma,
            COUNT(CASE WHEN consumo_wh_km > 0 THEN 1 END) AS matriculaciones_con_consumo
        FROM {tabla}
        WHERE es_universo_estudio
        GROUP BY 1, 2, 3, 4, 5, 6, 7
    )
    SELECT 
        Fecha,
        cod_provincia,
        titular_tipo,
        es_renting,
        tecnologia_grupo,
        canonizar_marca(marca_itv, modelo_itv) AS marca_canonica,
        canonizar_modelo(marca_itv, modelo_itv) AS modelo_canonico,
        SUM(matriculaciones) AS matriculaciones,
        SUM(autonomia_electrica_km_suma) AS autonomia_electrica_km_suma,
        SUM(matriculaciones_con_autonomia) AS matriculaciones_con_autonomia,
        SUM(kw_itv_suma) AS kw_itv_suma,
        SUM(matriculaciones_con_kw) AS matriculaciones_con_kw,
        SUM(consumo_wh_km_suma) AS consumo_wh_km_suma,
        SUM(matriculaciones_con_consumo) AS matriculaciones_con_consumo
    FROM agg_raw
    GROUP BY 1, 2, 3, 4, 5, 6, 7
    """
    fact_table = con.execute(q_fact).fetchdf()
    fact_table.to_parquet(DIR_POWERBI_DATA / "FactMatriculaciones.parquet", index=False, compression="zstd")
    tamano_fact_mb = (DIR_POWERBI_DATA / "FactMatriculaciones.parquet").stat().st_size / (1024 * 1024)
    print(f" OK ({len(fact_table):,} filas | {tamano_fact_mb:.2f} MB)")

    duracion = time.time() - t0
    print("\n" + "=" * 90)
    print(f"PROCESO COMPLETADO EN {duracion:.2f} SEGUNDOS.")
    print("Todas las tablas analíticas y el modelo Power BI han sido exportados exitosamente.")
    print("=" * 90)


if __name__ == "__main__":
    generar_tablas_analiticas()
