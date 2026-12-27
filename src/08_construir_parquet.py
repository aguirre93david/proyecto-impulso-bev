"""
Módulo de Construcción y Consolidación del Parquet Final - Proyecto 'Impulso Coche Eléctrico España'
Fase 4: Consolidación vía DuckDB, ordenación cronológica, compresión ZSTD y reconciliación exacta.
"""

from __future__ import annotations
import os
import sys
import json
import time
import datetime
from pathlib import Path
import importlib
import duckdb

# Asegurar salida UTF-8 en Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")
PROJECT_ROOT = config_module.PROJECT_ROOT
DIR_DATA_INTERIM = config_module.DIR_DATA_INTERIM
DIR_DATA_PROCESSED = config_module.DIR_DATA_PROCESSED
DIR_DATA_AUDITS = config_module.DIR_DATA_AUDITS
FECHA_CORTE = str(config_module.FECHA_CORTE)

DIR_LOTES = DIR_DATA_INTERIM / "lotes"
ARCHIVO_ESTADO = DIR_DATA_INTERIM / "estado_ingesta.json"
ARCHIVO_PARQUET_FINAL = DIR_DATA_PROCESSED / "matriculaciones_matraba.parquet"
ARCHIVO_PARQUET_TMP = DIR_DATA_PROCESSED / "matriculaciones_matraba.parquet.tmp"
INFORME_RECONCILIACION = DIR_DATA_AUDITS / "informe_extraccion_parquet.txt"


def construir_parquet_consolidado() -> dict:
    """
    Consolida todos los lotes de data/interim/lotes/*.parquet usando DuckDB,
    ordena por fec_proceso, origen_archivo, origen_linea con compresión ZSTD,
    audita reconciliación y promueve el archivo atómicamente.
    """
    t0 = time.time()
    print("=" * 90)
    print("CONSOLIDACIÓN Y CONSTRUCCIÓN DEL PARQUET FINAL (FASE 4)")
    print(f"Carpeta Lotes      : {DIR_LOTES}")
    print(f"Destino Parquet    : {ARCHIVO_PARQUET_FINAL}")
    print("=" * 90)

    # 1. Cargar estado de ingesta
    if not ARCHIVO_ESTADO.exists():
        raise FileNotFoundError(f"No existe el fichero de estado de ingesta: {ARCHIVO_ESTADO}. Ejecute 06_extraer_matraba.py primero.")

    with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as f:
        estado = json.load(f)

    archivos_estado = estado.get("archivos", {})
    if not archivos_estado:
        raise ValueError("El estado de ingesta no contiene archivos procesados.")

    # 2. Verificar existencia de lotes Parquet
    lotes_parquet = list(DIR_LOTES.glob("*.parquet"))
    if not lotes_parquet:
        raise FileNotFoundError(f"No se encontraron ficheros Parquet en {DIR_LOTES}.")

    print(f"Lotes Parquet encontrados en disco: {len(lotes_parquet)}")
    print(f"Ficheros registrados en estado    : {len(archivos_estado)}")

    # 3. Sumar métricas de reconciliación desde el estado
    total_lineas_txt = sum(info["lineas_totales"] for info in archivos_estado.values())
    total_cabeceras_txt = sum(info["cabeceras"] for info in archivos_estado.values())
    total_parseadas_txt = sum(info["registros_parseados"] for info in archivos_estado.values())
    total_rechazadas_txt = sum(info["registros_rechazados"] for info in archivos_estado.values())
    total_filas_lotes_esperadas = sum(info["parquet_filas"] for info in archivos_estado.values())

    # Comprobación matemática en lotes
    assert total_lineas_txt == (total_cabeceras_txt + total_parseadas_txt + total_rechazadas_txt), (
        f"Inconsistencia en estado: lineas_totales ({total_lineas_txt}) != "
        f"cabeceras ({total_cabeceras_txt}) + parseadas ({total_parseadas_txt}) + rechazadas ({total_rechazadas_txt})"
    )
    assert total_parseadas_txt == total_filas_lotes_esperadas, (
        f"Inconsistencia en estado: parseadas ({total_parseadas_txt}) != filas_lotes ({total_filas_lotes_esperadas})"
    )

    # 4. Consolidación vía DuckDB (solo lotes confirmados en estado_ingesta.json)
    DIR_DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    if ARCHIVO_PARQUET_TMP.exists():
        ARCHIVO_PARQUET_TMP.unlink()

    rutas_lotes_estado = [
        str((PROJECT_ROOT / info["parquet_path"]).resolve()).replace("\\", "/")
        for info in archivos_estado.values()
    ]
    lista_lotes_sql = ", ".join(f"'{r}'" for r in rutas_lotes_estado)
    ruta_tmp_sql = str(ARCHIVO_PARQUET_TMP).replace("\\", "/")

    print(f"\nConsolidando y ordenando {len(rutas_lotes_estado)} lotes con DuckDB (ZSTD | corte <= {FECHA_CORTE})...")
    con = duckdb.connect()
    dir_temp_duckdb = DIR_DATA_INTERIM / "duckdb_temp"
    dir_temp_duckdb.mkdir(parents=True, exist_ok=True)
    ruta_temp_duckdb = str(dir_temp_duckdb).replace("\\", "/")
    con.execute(f"SET temp_directory = '{ruta_temp_duckdb}';")
    con.execute("SET max_memory = '3GB';")
    con.execute("SET preserve_insertion_order = false;")

    query_copy = f"""
        COPY (
            SELECT *
            FROM read_parquet([{lista_lotes_sql}])
            ORDER BY fec_proceso NULLS LAST, origen_archivo, origen_linea
        ) TO '{ruta_tmp_sql}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """
    con.execute(query_copy)

    # 5. Validación del Parquet Consolidado Temporal
    print("Verificando integridad y recuentos del Parquet generado...")
    recuento_final = con.execute(f"SELECT COUNT(*) FROM read_parquet('{ruta_tmp_sql}')").fetchone()[0]
    tamano_final_bytes = ARCHIVO_PARQUET_TMP.stat().st_size
    tamano_final_mb = tamano_final_bytes / (1024 * 1024)

    # Inspección de esquema y fechas
    info_fechas = con.execute(f"""
        SELECT 
            MIN(fec_matricula) AS min_fec_mat,
            MAX(fec_matricula) AS max_fec_mat,
            MIN(fec_proceso) AS min_fec_proc,
            MAX(fec_proceso) AS max_fec_proc,
            COUNT(CASE WHEN es_universo_estudio THEN 1 END) AS total_universo,
            COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev
        FROM read_parquet('{ruta_tmp_sql}')
    """).fetchone()

    fecha_corte_obj = datetime.date.fromisoformat(FECHA_CORTE)
    if info_fechas[3] > fecha_corte_obj:
        raise ValueError(
            f"ERROR DE CORTE TEMPORAL: MAX(fec_proceso) = {info_fechas[3]} supera fecha_corte = {FECHA_CORTE}."
        )

    # 6. Reconciliación 100% Exacta
    reconciliacion_ok = (recuento_final == total_parseadas_txt == total_filas_lotes_esperadas)
    diferencia_filas = recuento_final - total_parseadas_txt

    if not reconciliacion_ok:
        raise ValueError(
            f"ERROR CRÍTICO DE RECONCILIACIÓN: El Parquet final tiene {recuento_final:,} filas "
            f"pero se esperaban {total_parseadas_txt:,} (diferencia: {diferencia_filas})."
        )

    # 7. Promover atómicamente el archivo a producción
    if ARCHIVO_PARQUET_FINAL.exists():
        ARCHIVO_PARQUET_FINAL.unlink()
    os.replace(ARCHIVO_PARQUET_TMP, ARCHIVO_PARQUET_FINAL)
    duracion_total = time.time() - t0

    # 8. Generar Informe de Auditoría y Reconciliación
    DIR_DATA_AUDITS.mkdir(parents=True, exist_ok=True)
    informe_lineas = [
        "=" * 90,
        "INFORME DE AUDITORÍA Y RECONCILIACIÓN DE EXTRACCIÓN PARQUET (FASE 4)",
        "Proyecto: Impulso Coche Eléctrico España | Calidad e Integridad de Series Temporales DGT",
        f"Fecha y Hora de Consolidación : {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Archivo Parquet Final         : {ARCHIVO_PARQUET_FINAL}",
        "=" * 90,
        "",
        "1. RESUMEN DE LA FUENTE Y RECONCILIACIÓN MATEMÁTICA:",
        f"   - Ficheros TXT procesados              : {len(archivos_estado):,} ficheros",
        f"   - Líneas totales leídas de los TXT     : {total_lineas_txt:,} líneas",
        f"   - Líneas de cabecera descartadas       : {total_cabeceras_txt:,} líneas (1 por fichero)",
        f"   - Registros de datos parseados         : {total_parseadas_txt:,} registros",
        f"   - Registros rechazados por longitud    : {total_rechazadas_txt:,} registros",
        f"   - Filas consolidadas en Parquet final  : {recuento_final:,} filas",
        f"   - Fórmula de Reconciliación            : {total_lineas_txt:,} = {total_cabeceras_txt:,} + {recuento_final:,} + {total_rechazadas_txt:,}",
        f"   - Estado de Reconciliación             : {'APROBADA AL 100% (COINCIDENCIA EXACTA)' if reconciliacion_ok else 'FALLIDA'}",
        "",
        "2. CARACTERÍSTICAS FÍSICAS DEL PARQUET:",
        f"   - Tamaño en disco                      : {tamano_final_mb:.2f} MB ({tamano_final_bytes:,} bytes)",
        f"   - Formato y Compresión                 : Parquet estándar, ZSTD",
        f"   - Ordenación Física                    : fec_proceso NULLS LAST, origen_archivo, origen_linea",
        f"   - Tiempo Total de Consolidación        : {duracion_total:.2f} segundos",
        "",
        "3. VERIFICACIÓN METODOLÓGICA Y RANGOS PRELIMINARES:",
        f"   - Rango FEC_MATRICULA                  : [{info_fechas[0]} a {info_fechas[1]}]",
        f"   - Rango FEC_PROCESO                    : [{info_fechas[2]} a {info_fechas[3]}]",
        f"   - Registros Universo Estudio (40+N+1)  : {info_fechas[4]:,} ({info_fechas[4]/recuento_final*100:.2f}%)",
        f"   - Registros BEV Totales (todos tipos)  : {info_fechas[5]:,} ({info_fechas[5]/recuento_final*100:.2f}%)",
        "",
        "4. DETALLE DE FICHEROS PROCESADOS (TOP 10 Y ÚLTIMOS 10):"
    ]

    items_archivos = list(archivos_estado.items())
    muestra_archivos = items_archivos[:10] + (items_archivos[-10:] if len(items_archivos) > 20 else [])
    for k, v in muestra_archivos:
        informe_lineas.append(
            f"   * {k:<30} | Tipo: {v['tipo_origen']:<7} | Líneas: {v['lineas_totales']:>8,} | "
            f"Cabeceras: {v['cabeceras']} | Filas: {v['parquet_filas']:>8,} | Rechazadas: {v['registros_rechazados']}"
        )

    informe_lineas.extend([
        "",
        "=" * 90,
        "CONCLUSIÓN DE INGENIERÍA DE DATOS:",
        "El Parquet final de Fase 4 matriculaciones_matraba.parquet ha sido validado, verificado y",
        "reconciliado contra las fuentes originales TXT con 0 pérdidas de información y 0 desvíos.",
        "=" * 90
    ])

    informe_texto = "\n".join(informe_lineas)
    with open(INFORME_RECONCILIACION, "w", encoding="utf-8") as f:
        f.write(informe_texto)

    print("\n" + informe_texto)
    return {
        "recuento_final": recuento_final,
        "tamano_mb": tamano_final_mb,
        "reconciliacion_ok": reconciliacion_ok,
        "duracion_segundos": duracion_total
    }


if __name__ == "__main__":
    construir_parquet_consolidado()
