"""
Módulo de Extracción Incremental por Lotes MATRABA - Proyecto 'Impulso Coche Eléctrico España'
Fase 4: Ingesta controlada, vectorizada e incremental desde TXT a Parquet por lote.
"""

from __future__ import annotations
import os
import sys
import json
import time
import argparse
import datetime
from pathlib import Path
import importlib
import re
import pyarrow as pa
import pyarrow.parquet as pq

# Asegurar salida UTF-8 en Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")
PROJECT_ROOT = config_module.PROJECT_ROOT
DIR_DATA_INTERIM = config_module.DIR_DATA_INTERIM
RUTA_ORIGEN_TXT = Path(config_module.RUTA_ORIGEN_TXT)
ENCODING_TXT = config_module.ENCODING_TXT
FECHA_INICIO_STR = str(config_module.FECHA_INICIO)
FECHA_CORTE_STR = str(config_module.FECHA_CORTE)

# Importar módulo de transformación
tv = importlib.import_module("07_transformar_variables")

DIR_LOTES = DIR_DATA_INTERIM / "lotes"
ARCHIVO_ESTADO = DIR_DATA_INTERIM / "estado_ingesta.json"


# =============================================================================
# 1. GESTIÓN DEL ESTADO DE INGESTA (IDEMPOTENCIA E INCREMENTALIDAD)
# =============================================================================

def cargar_estado_ingesta() -> dict:
    """Carga el estado de ingesta previo o inicializa una estructura vacía."""
    if ARCHIVO_ESTADO.exists():
        try:
            with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[ADVERTENCIA] Error leyendo {ARCHIVO_ESTADO}: {e}. Se reinicializa estado.")
    return {
        "version": "1.0",
        "ultima_actualizacion": None,
        "total_archivos_procesados": 0,
        "archivos": {}
    }


def guardar_estado_ingesta(estado: dict) -> None:
    """Guarda el estado de ingesta atómicamente."""
    DIR_DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    estado["ultima_actualizacion"] = datetime.datetime.now().isoformat()
    estado["total_archivos_procesados"] = len(estado["archivos"])
    archivo_tmp = ARCHIVO_ESTADO.with_suffix(".json.tmp")
    with open(archivo_tmp, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=2, ensure_ascii=False)
    os.replace(archivo_tmp, ARCHIVO_ESTADO)


# =============================================================================
# 2. PARSEO Y TRANSFORMACIÓN POR FICHERO (STREAMING VECTORIZADO)
# =============================================================================

def procesar_fichero_txt(
    ruta_txt: Path,
    ruta_salida_parquet: Path,
    force: bool = False
) -> dict:
    """
    Lee un archivo TXT, valida cabecera y 714 caracteres, transforma registros
    y escribe data/interim/lotes/<nombre>.parquet con compresión ZSTD.
    """
    nombre_archivo = ruta_txt.name
    tipo_origen = "MENSUAL" if nombre_archivo.startswith("export_mensual_mat_") else "DIARIO"
    stat = ruta_txt.stat()
    tamano_bytes = stat.st_size
    mtime = stat.st_mtime

    cols = {f.name: [] for f in tv.SCHEMA_MATRABA}
    lineas_totales = 0
    cabeceras = 0
    registros_rechazados = 0
    registros_parseados = 0
    errores_fechas_contador = 0

    t0 = time.time()
    with open(ruta_txt, "r", encoding=ENCODING_TXT, errors="replace") as f:
        for idx_linea, raw_line in enumerate(f, start=1):
            lineas_totales += 1
            line = raw_line.rstrip("\r\n")

            # Validación de línea 1 (cabecera informativa DGT)
            if idx_linea == 1:
                if line.startswith("Vehículos matriculados."):
                    cabeceras += 1
                    continue
                else:
                    # En caso anómalo de no tener cabecera estándar, registrar advertencia
                    print(f"  [AVISO] Línea 1 en {nombre_archivo} no contiene cabecera estándar: {line[:50]!r}")
                    # Si tiene 714 caracteres, procesarlo como registro; si no, tratar como cabecera/descarte
                    if len(line) != 714:
                        cabeceras += 1
                        continue

            # Validación de longitud exacta de 714 caracteres
            if len(line) != 714:
                registros_rechazados += 1
                continue

            # Extracción y validación de fechas
            f_mat_raw = line[0:8]
            f_mat, ok_mat = tv.parsear_fecha_dgt(f_mat_raw)
            if not ok_mat:
                errores_fechas_contador += 1

            f_tram_raw = line[157:165]
            f_tram, ok_tram = tv.parsear_fecha_dgt(f_tram_raw)
            if not ok_tram:
                errores_fechas_contador += 1

            f_proc_raw = line[706:714]
            f_proc, ok_proc = tv.parsear_fecha_dgt(f_proc_raw)
            if not ok_proc:
                errores_fechas_contador += 1

            f_prim_raw = line[170:178]
            f_prim, ok_prim = tv.parsear_fecha_dgt(f_prim_raw)
            if not ok_prim:
                errores_fechas_contador += 1

            # Códigos limpios
            cod_clase_mat = line[8:9].strip()
            marca_itv = line[17:47].strip()
            modelo_itv = line[47:69].strip()
            cod_procedencia_itv = line[69:70].strip()
            bastidor_itv = line[70:91].strip()
            cod_tipo = line[91:93].strip()
            cod_propulsion_itv = line[93:94].strip()
            cod_provincia_veh = line[152:154].strip()
            cod_provincia_mat = line[154:156].strip()
            clave_tramite = line[156:157].strip()
            codigo_postal = line[165:170].strip()
            ind_nuevo_usado = line[178:179].strip()
            persona_fisica_juridica_raw = line[179:180].strip()
            codigo_itv = line[180:189].strip()
            servicio = line[189:192].strip()
            cod_municipio_ine_veh = line[192:197].strip()
            municipio = line[197:227].strip()
            renting_raw = line[242:243].strip()
            fabricante_itv = line[344:414].strip()
            categoria_homologacion_ue = line[426:430].strip()
            carroceria = line[430:434].strip()
            nivel_emisiones_euro = line[437:445].strip()
            categoria_electrica_raw = line[453:457].strip()
            tipo_alimentacion_itv = line[650:651].strip()

            # Normalizaciones derivadas
            titular_tipo = tv.normalizar_titular_tipo(persona_fisica_juridica_raw)
            es_renting = tv.normalizar_es_renting(renting_raw)
            tecnologia_grupo = tv.normalizar_tecnologia_grupo(categoria_electrica_raw, cod_propulsion_itv)
            es_universo = tv.evaluar_universo_estudio(cod_tipo, ind_nuevo_usado, clave_tramite)

            # Numéricos limpios
            cilindrada_cc = tv.parsear_int(line[94:99])
            potencia_cvf = tv.parsear_float(line[99:105])
            tara_kg = tv.parsear_int(line[105:111])
            peso_max_kg = tv.parsear_int(line[111:117])
            num_plazas = tv.parsear_int(line[117:120])
            kw_itv = tv.parsear_float(line[227:234])
            co2_gr_km = tv.parsear_int(line[237:242])
            consumo_wh_km = tv.parsear_int(line[445:449])
            autonomia_electrica_km = tv.parsear_autonomia(line[457:463])

            # Inserción columnar directa
            cols["origen_archivo"].append(nombre_archivo)
            cols["origen_tipo"].append(tipo_origen)
            cols["origen_linea"].append(idx_linea)
            cols["fec_matricula"].append(f_mat)
            cols["fec_matricula_raw"].append(f_mat_raw.strip())
            cols["fec_tramite"].append(f_tram)
            cols["fec_tramite_raw"].append(f_tram_raw.strip())
            cols["fec_proceso"].append(f_proc)
            cols["fec_proceso_raw"].append(f_proc_raw.strip())
            cols["fec_prim_matriculacion"].append(f_prim)
            cols["fec_prim_matriculacion_raw"].append(f_prim_raw.strip())
            cols["cod_clase_mat"].append(cod_clase_mat)
            cols["marca_itv"].append(marca_itv)
            cols["modelo_itv"].append(modelo_itv)
            cols["cod_procedencia_itv"].append(cod_procedencia_itv)
            cols["bastidor_itv"].append(bastidor_itv)
            cols["cod_tipo"].append(cod_tipo)
            cols["cod_propulsion_itv"].append(cod_propulsion_itv)
            cols["cod_provincia_veh"].append(cod_provincia_veh)
            cols["cod_provincia_mat"].append(cod_provincia_mat)
            cols["clave_tramite"].append(clave_tramite)
            cols["codigo_postal"].append(codigo_postal)
            cols["ind_nuevo_usado"].append(ind_nuevo_usado)
            cols["persona_fisica_juridica_raw"].append(persona_fisica_juridica_raw)
            cols["codigo_itv"].append(codigo_itv)
            cols["servicio"].append(servicio)
            cols["cod_municipio_ine_veh"].append(cod_municipio_ine_veh)
            cols["municipio"].append(municipio)
            cols["renting_raw"].append(renting_raw)
            cols["categoria_homologacion_ue"].append(categoria_homologacion_ue)
            cols["carroceria"].append(carroceria)
            cols["nivel_emisiones_euro"].append(nivel_emisiones_euro)
            cols["categoria_electrica_raw"].append(categoria_electrica_raw)
            cols["fabricante_itv"].append(fabricante_itv)
            cols["tipo_alimentacion_itv"].append(tipo_alimentacion_itv)
            cols["titular_tipo"].append(titular_tipo)
            cols["es_renting"].append(es_renting)
            cols["tecnologia_grupo"].append(tecnologia_grupo)
            cols["es_universo_estudio"].append(es_universo)
            cols["cilindrada_cc"].append(cilindrada_cc)
            cols["potencia_cvf"].append(potencia_cvf)
            cols["tara_kg"].append(tara_kg)
            cols["peso_max_kg"].append(peso_max_kg)
            cols["num_plazas"].append(num_plazas)
            cols["kw_itv"].append(kw_itv)
            cols["co2_gr_km"].append(co2_gr_km)
            cols["consumo_wh_km"].append(consumo_wh_km)
            cols["autonomia_electrica_km"].append(autonomia_electrica_km)

            registros_parseados += 1

    # Construir PyArrow Table y escribir Parquet temporalmente
    tabla_arrow = pa.Table.from_arrays(
        [pa.array(cols[f.name], type=f.type) for f in tv.SCHEMA_MATRABA],
        schema=tv.SCHEMA_MATRABA
    )
    
    DIR_LOTES.mkdir(parents=True, exist_ok=True)
    ruta_tmp_parquet = ruta_salida_parquet.with_suffix(".parquet.tmp")
    pq.write_table(tabla_arrow, ruta_tmp_parquet, compression="zstd")
    os.replace(ruta_tmp_parquet, ruta_salida_parquet)

    duracion = time.time() - t0
    tamano_mb = ruta_salida_parquet.stat().st_size / (1024 * 1024)

    return {
        "nombre_archivo": nombre_archivo,
        "tipo_origen": tipo_origen,
        "tamano_bytes_txt": tamano_bytes,
        "mtime": mtime,
        "lineas_totales": lineas_totales,
        "cabeceras": cabeceras,
        "registros_parseados": registros_parseados,
        "registros_rechazados": registros_rechazados,
        "parquet_path": str(ruta_salida_parquet.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "parquet_filas": tabla_arrow.num_rows,
        "parquet_tamano_mb": round(tamano_mb, 2),
        "duracion_segundos": round(duracion, 2),
        "errores_fechas": errores_fechas_contador,
        "fecha_ingesta": datetime.datetime.now().isoformat()
    }


# =============================================================================
# 3. ORQUESTADOR DE INGESTA
# =============================================================================

def _extraer_fecha_fichero(nombre: str) -> datetime.date | None:
    """Extrae la fecha de referencia de un fichero mensual o diario MATRABA."""
    m_dia = re.match(r"^export_mat_(\d{4})(\d{2})(\d{2})\.txt$", nombre)
    if m_dia:
        y, m, d = map(int, m_dia.groups())
        return datetime.date(y, m, d)
    m_men = re.match(r"^export_mensual_mat_(\d{4})(\d{2})\.txt$", nombre)
    if m_men:
        y, m = map(int, m_men.groups())
        return datetime.date(y, m, 1)
    return None


def ejecutar_extraccion(
    limit: int | None = None,
    force: bool = False,
    archivo_especifico: str | None = None
) -> list[dict]:
    """Recorre los TXT ordenados cronológicamente dentro de [fecha_inicio, fecha_corte] y los procesa incrementalmente."""
    DIR_LOTES.mkdir(parents=True, exist_ok=True)
    estado = cargar_estado_ingesta()

    fecha_inicio = datetime.date.fromisoformat(FECHA_INICIO_STR)
    fecha_corte = datetime.date.fromisoformat(FECHA_CORTE_STR)

    # Obtener lista de ficheros TXT ordenados y filtrar por ventana temporal configurada
    todos_los_txt = sorted(RUTA_ORIGEN_TXT.glob("*.txt"))
    ficheros_en_ventana = []
    ficheros_fuera_corte = []
    for p in todos_los_txt:
        f_ref = _extraer_fecha_fichero(p.name)
        if f_ref is not None and (f_ref < fecha_inicio or f_ref > fecha_corte):
            ficheros_fuera_corte.append((p.name, f_ref))
            continue
        ficheros_en_ventana.append(p)

    mensuales = [p for p in ficheros_en_ventana if p.name.startswith("export_mensual_mat_")]
    diarios = [p for p in ficheros_en_ventana if p.name.startswith("export_mat_")]
    otros = [p for p in ficheros_en_ventana if p not in mensuales and p not in diarios]
    ficheros_ordenados = mensuales + diarios + otros

    if archivo_especifico:
        ficheros_ordenados = [p for p in ficheros_ordenados if p.name == archivo_especifico]
        if not ficheros_ordenados:
            raise FileNotFoundError(f"No se encontró el fichero específico dentro de la ventana: {archivo_especifico}")

    print("=" * 80)
    print("PIPELINE DE EXTRACCIÓN INCREMENTAL POR LOTES - MATRABA (FASE 4)")
    print(f"Ruta Origen TXT : {RUTA_ORIGEN_TXT}")
    print(f"Carpeta Lotes   : {DIR_LOTES}")
    print(f"Ventana Config  : {fecha_inicio} a {fecha_corte}")
    print(f"Total Ficheros  : {len(ficheros_ordenados)} (Mensuales: {len(mensuales)}, Diarios: {len(diarios)})")
    if ficheros_fuera_corte:
        excluidos_str = ", ".join(f"{n} ({f})" for n, f in ficheros_fuera_corte)
        print(f"Excluidos Corte : {len(ficheros_fuera_corte)} -> {excluidos_str}")
    if limit:
        print(f"Límite fijado   : {limit} ficheros")
    if force:
        print("Modo Forzado    : SÍ (reprocesando aunque existan en estado)")
    print("=" * 80)

    procesados_en_esta_sesion = []
    conteo_candidatos = 0

    for idx, ruta_txt in enumerate(ficheros_ordenados, start=1):
        nombre = ruta_txt.name
        stat = ruta_txt.stat()
        ruta_parquet = DIR_LOTES / f"{ruta_txt.stem}.parquet"

        # Comprobar idempotencia
        ya_ingestado = (
            not force
            and nombre in estado["archivos"]
            and estado["archivos"][nombre].get("mtime") == stat.st_mtime
            and estado["archivos"][nombre].get("tamano_bytes_txt") == stat.st_size
            and ruta_parquet.exists()
        )

        if ya_ingestado:
            continue

        conteo_candidatos += 1
        if limit is not None and conteo_candidatos > limit:
            print(f"\n[INFO] Se alcanzó el límite solicitado de {limit} ficheros procesados.")
            break

        print(f"[{idx}/{len(ficheros_ordenados)}] Procesando {nombre} ({stat.st_size / (1024*1024):.1f} MB)...", end="", flush=True)

        info = procesar_fichero_txt(ruta_txt, ruta_parquet, force=force)
        estado["archivos"][nombre] = info
        guardar_estado_ingesta(estado)
        procesados_en_esta_sesion.append(info)

        print(f" OK -> {info['parquet_filas']:,} filas | {info['parquet_tamano_mb']} MB | {info['duracion_segundos']}s")

    print("\n" + "=" * 80)
    print(f"RESUMEN DE SESIÓN: {len(procesados_en_esta_sesion)} archivos procesados.")
    total_filas = sum(x["parquet_filas"] for x in procesados_en_esta_sesion)
    total_rechazadas = sum(x["registros_rechazados"] for x in procesados_en_esta_sesion)
    print(f"Total Filas Parquet Generadas : {total_filas:,}")
    print(f"Total Registros Rechazados     : {total_rechazadas}")
    print(f"Estado guardado en             : {ARCHIVO_ESTADO}")
    print("=" * 80)

    return procesados_en_esta_sesion


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extracción incremental por lotes de MATRABA a Parquet.")
    parser.add_argument("--limit", type=int, default=None, help="Límite de ficheros a procesar.")
    parser.add_argument("--force", action="store_true", help="Forzar reprocesamiento de ficheros ya ingestados.")
    parser.add_argument("--archivo", type=str, default=None, help="Nombre de fichero TXT específico a procesar.")
    args = parser.parse_args()

    ejecutar_extraccion(limit=args.limit, force=args.force, archivo_especifico=args.archivo)
