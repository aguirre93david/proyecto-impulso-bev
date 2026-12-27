"""
Módulo de Transformación y Normalización de Variables MATRABA - Proyecto 'Impulso Coche Eléctrico España'
Fase 4: Reglas de negocio para normalización categórica, limpieza de códigos, parseo de fechas y casting numérico.
"""

from __future__ import annotations
import datetime
from typing import Any
import pyarrow as pa


# =============================================================================
# 1. ESQUEMA FORMAL PYARROW DEL PARQUET FINAL
# =============================================================================

SCHEMA_MATRABA = pa.schema([
    # Trazabilidad
    pa.field("origen_archivo", pa.string(), nullable=False),
    pa.field("origen_tipo", pa.string(), nullable=False),  # MENSUAL / DIARIO
    pa.field("origen_linea", pa.int32(), nullable=False),  # Número de línea en TXT original

    # Fechas (DATE y _raw de trazabilidad)
    pa.field("fec_matricula", pa.date32(), nullable=True),
    pa.field("fec_matricula_raw", pa.string(), nullable=True),
    pa.field("fec_tramite", pa.date32(), nullable=True),
    pa.field("fec_tramite_raw", pa.string(), nullable=True),
    pa.field("fec_proceso", pa.date32(), nullable=True),
    pa.field("fec_proceso_raw", pa.string(), nullable=True),
    pa.field("fec_prim_matriculacion", pa.date32(), nullable=True),
    pa.field("fec_prim_matriculacion_raw", pa.string(), nullable=True),

    # Códigos Limpios
    pa.field("cod_clase_mat", pa.string(), nullable=True),
    pa.field("marca_itv", pa.string(), nullable=True),
    pa.field("modelo_itv", pa.string(), nullable=True),
    pa.field("cod_procedencia_itv", pa.string(), nullable=True),
    pa.field("bastidor_itv", pa.string(), nullable=True),
    pa.field("cod_tipo", pa.string(), nullable=True),
    pa.field("cod_propulsion_itv", pa.string(), nullable=True),
    pa.field("cod_provincia_veh", pa.string(), nullable=True),
    pa.field("cod_provincia_mat", pa.string(), nullable=True),
    pa.field("clave_tramite", pa.string(), nullable=True),
    pa.field("codigo_postal", pa.string(), nullable=True),
    pa.field("ind_nuevo_usado", pa.string(), nullable=True),
    pa.field("persona_fisica_juridica_raw", pa.string(), nullable=True),
    pa.field("codigo_itv", pa.string(), nullable=True),
    pa.field("servicio", pa.string(), nullable=True),
    pa.field("cod_municipio_ine_veh", pa.string(), nullable=True),
    pa.field("municipio", pa.string(), nullable=True),
    pa.field("renting_raw", pa.string(), nullable=True),
    pa.field("categoria_homologacion_ue", pa.string(), nullable=True),
    pa.field("carroceria", pa.string(), nullable=True),
    pa.field("nivel_emisiones_euro", pa.string(), nullable=True),
    pa.field("categoria_electrica_raw", pa.string(), nullable=True),
    pa.field("fabricante_itv", pa.string(), nullable=True),
    pa.field("tipo_alimentacion_itv", pa.string(), nullable=True),

    # Variables Derivadas Normalizadas
    pa.field("titular_tipo", pa.string(), nullable=False),  # FISICA / JURIDICA / UNKNOWN
    pa.field("es_renting", pa.string(), nullable=False),    # S / N / UNKNOWN
    pa.field("tecnologia_grupo", pa.string(), nullable=False),  # BEV / PHEV / REEV / HEV / GASOLINA / DIESEL / etc.
    pa.field("es_universo_estudio", pa.bool_(), nullable=False),  # cod_tipo=='40' & ind_nuevo_usado=='N' & clave_tramite=='1'

    # Variables Numéricas (NULL si vacío o asteriscos, nunca 0)
    pa.field("cilindrada_cc", pa.int32(), nullable=True),
    pa.field("potencia_cvf", pa.float32(), nullable=True),
    pa.field("tara_kg", pa.int32(), nullable=True),
    pa.field("peso_max_kg", pa.int32(), nullable=True),
    pa.field("num_plazas", pa.int16(), nullable=True),
    pa.field("kw_itv", pa.float32(), nullable=True),
    pa.field("co2_gr_km", pa.int16(), nullable=True),
    pa.field("consumo_wh_km", pa.int32(), nullable=True),
    pa.field("autonomia_electrica_km", pa.int32(), nullable=True)
])


# =============================================================================
# 2. FUNCIONES DE NORMALIZACIÓN Y PARSEO
# =============================================================================

def normalizar_titular_tipo(persona_raw: str | None) -> str:
    """
    Normaliza la personalidad jurídica según AGENTS.md y DOSSIER_MAESTRO.md:
    - 'D' -> 'FISICA'
    - 'X' -> 'JURIDICA'
    - Cualquier otro valor, blanco o nulo -> 'UNKNOWN' (NUNCA imputar a 'D').
    """
    if not persona_raw:
        return "UNKNOWN"
    val = persona_raw.strip().upper()
    if val == "D":
        return "FISICA"
    elif val == "X":
        return "JURIDICA"
    return "UNKNOWN"


def normalizar_es_renting(renting_raw: str | None) -> str:
    """
    Normaliza el indicador de renting según el manual oficial DGT:
    - 'S' -> 'S' (destinado a renting)
    - 'N', '' o None -> 'N' (no destinado a renting, manual: 'N o blanco')
    - Cualquier otro valor anómalo -> 'UNKNOWN'
    """
    if not renting_raw:
        return "N"
    val = renting_raw.strip().upper()
    if val == "S":
        return "S"
    elif val in ("N", ""):
        return "N"
    return "UNKNOWN"


def normalizar_tecnologia_grupo(categoria_electrica_raw: str | None, cod_propulsion_raw: str | None) -> str:
    """
    Clasifica el grupo tecnológico del vehículo:
    1. Prioriza CATEGORIA_VEHICULO_ELECTRICO (BEV, PHEV, REEV, HEV).
    2. Si está vacía o sin categoría eléctrica, recurre a COD_PROPULSION_ITV:
       - '0' -> 'GASOLINA'
       - '1' -> 'DIESEL'
       - '2' -> 'ELECTRICO_SIN_CAT'
       - '6', '7', '8' -> 'GAS_GLP_GNC_GNL'
       - '9' -> 'HIDROGENO'
       - Resto -> 'OTROS_SIN_CLASIFICAR'
    """
    cat_elec = (categoria_electrica_raw or "").strip().upper()
    if cat_elec in ("BEV", "PHEV", "REEV", "HEV"):
        return cat_elec

    prop = (cod_propulsion_raw or "").strip().upper()
    if prop == "0":
        return "GASOLINA"
    elif prop == "1":
        return "DIESEL"
    elif prop == "2":
        return "ELECTRICO_SIN_CAT"
    elif prop in ("6", "7", "8"):
        return "GAS_GLP_GNC_GNL"
    elif prop == "9":
        return "HIDROGENO"
    else:
        return "OTROS_SIN_CLASIFICAR"


def evaluar_universo_estudio(cod_tipo: str | None, ind_nuevo_usado: str | None, clave_tramite: str | None) -> bool:
    """
    Determina si el registro pertenece al universo del estudio:
    Turismos (40) Nuevos (N) con Matriculación Ordinaria (1).
    """
    t = (cod_tipo or "").strip()
    nu = (ind_nuevo_usado or "").strip().upper()
    ct = (clave_tramite or "").strip()
    return (t == "40" and nu == "N" and ct == "1")


def parsear_fecha_dgt(raw: str | None) -> tuple[datetime.date | None, bool]:
    """
    Parsea una fecha en formato DDMMYYYY de la DGT.
    Devuelve (datetime.date | None, es_valida: bool).
    """
    if not raw:
        return None, True
    s = raw.strip()
    if not s or s == "00000000" or "*" in s:
        return None, True

    if len(s) == 8 and s.isdigit():
        d = int(s[0:2])
        m = int(s[2:4])
        y = int(s[4:8])
        if 1900 <= y <= 2035 and 1 <= m <= 12 and 1 <= d <= 31:
            try:
                return datetime.date(y, m, d), True
            except ValueError:
                return None, False
    return None, False


def parsear_int(raw: str | None) -> int | None:
    """
    Convierte una cadena a entero (Int32/Int16).
    Devuelve None si está vacía, contiene asteriscos o es inválida.
    NUNCA convierte nulos a 0.
    """
    if not raw:
        return None
    s = raw.strip()
    if not s or "*" in s:
        return None
    try:
        return int(round(float(s)))
    except (ValueError, TypeError):
        return None


def parsear_float(raw: str | None) -> float | None:
    """
    Convierte una cadena a flotante (Float32).
    Devuelve None si está vacía, contiene asteriscos o es inválida.
    NUNCA convierte nulos a 0.
    """
    if not raw:
        return None
    s = raw.strip()
    if not s or "*" in s:
        return None
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def parsear_autonomia(raw: str | None) -> int | None:
    """
    Parsea la autonomía de vehículo eléctrico en km (Int32).
    DGT MATRABA almacena el campo 55 en CHAR(6) con 2 decimales implícitos (ej. 032500 -> 325 km).
    Si viene con 6 dígitos y valor >= 100, se divide entre 100.
    Devuelve None si está vacío, asteriscos o inválido. NUNCA convierte nulos a 0.
    """
    if not raw:
        return None
    s = raw.strip()
    if not s or "*" in s:
        return None
    try:
        f = float(s)
        if len(s) == 6 and f >= 100:
            return int(round(f / 100.0))
        return int(round(f))
    except (ValueError, TypeError):
        return None


# =============================================================================
# 3. TRANSFORMADOR VECTORIZADO / POR REGISTRO
# =============================================================================

def transformar_linea_matraba(
    line: str,
    origen_archivo: str,
    origen_tipo: str,
    origen_linea: int
) -> tuple[dict[str, Any], list[str]]:
    """
    Extrae los campos de una línea de 714 caracteres y aplica todas las transformaciones.
    Devuelve (registro_dict, lista_errores_fecha).
    """
    errores_fecha = []

    # Fechas
    fec_mat_raw = line[0:8]
    fec_mat, val_mat = parsear_fecha_dgt(fec_mat_raw)
    if not val_mat:
        errores_fecha.append(f"fec_matricula:{fec_mat_raw}")

    fec_tram_raw = line[157:165]
    fec_tram, val_tram = parsear_fecha_dgt(fec_tram_raw)
    if not val_tram:
        errores_fecha.append(f"fec_tramite:{fec_tram_raw}")

    fec_proc_raw = line[706:714]
    fec_proc, val_proc = parsear_fecha_dgt(fec_proc_raw)
    if not val_proc:
        errores_fecha.append(f"fec_proceso:{fec_proc_raw}")

    fec_prim_mat_raw = line[170:178]
    fec_prim_mat, val_prim = parsear_fecha_dgt(fec_prim_mat_raw)
    if not val_prim:
        errores_fecha.append(f"fec_prim_matriculacion:{fec_prim_mat_raw}")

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

    # Variables Derivadas
    titular_tipo = normalizar_titular_tipo(persona_fisica_juridica_raw)
    es_renting = normalizar_es_renting(renting_raw)
    tecnologia_grupo = normalizar_tecnologia_grupo(categoria_electrica_raw, cod_propulsion_itv)
    es_universo = evaluar_universo_estudio(cod_tipo, ind_nuevo_usado, clave_tramite)

    # Variables Numéricas
    cilindrada_cc = parsear_int(line[94:99])
    potencia_cvf = parsear_float(line[99:105])
    tara_kg = parsear_int(line[105:111])
    peso_max_kg = parsear_int(line[111:117])
    num_plazas = parsear_int(line[117:120])
    kw_itv = parsear_float(line[227:234])
    co2_gr_km = parsear_int(line[237:242])
    consumo_wh_km = parsear_int(line[445:449])
    autonomia_electrica_km = parsear_autonomia(line[457:463])

    registro = {
        "origen_archivo": origen_archivo,
        "origen_tipo": origen_tipo,
        "origen_linea": origen_linea,
        "fec_matricula": fec_mat,
        "fec_matricula_raw": fec_mat_raw.strip(),
        "fec_tramite": fec_tram,
        "fec_tramite_raw": fec_tram_raw.strip(),
        "fec_proceso": fec_proc,
        "fec_proceso_raw": fec_proc_raw.strip(),
        "fec_prim_matriculacion": fec_prim_mat,
        "fec_prim_matriculacion_raw": fec_prim_mat_raw.strip(),
        "cod_clase_mat": cod_clase_mat,
        "marca_itv": marca_itv,
        "modelo_itv": modelo_itv,
        "cod_procedencia_itv": cod_procedencia_itv,
        "bastidor_itv": bastidor_itv,
        "cod_tipo": cod_tipo,
        "cod_propulsion_itv": cod_propulsion_itv,
        "cod_provincia_veh": cod_provincia_veh,
        "cod_provincia_mat": cod_provincia_mat,
        "clave_tramite": clave_tramite,
        "codigo_postal": codigo_postal,
        "ind_nuevo_usado": ind_nuevo_usado,
        "persona_fisica_juridica_raw": persona_fisica_juridica_raw,
        "codigo_itv": codigo_itv,
        "servicio": servicio,
        "cod_municipio_ine_veh": cod_municipio_ine_veh,
        "municipio": municipio,
        "renting_raw": renting_raw,
        "categoria_homologacion_ue": categoria_homologacion_ue,
        "carroceria": carroceria,
        "nivel_emisiones_euro": nivel_emisiones_euro,
        "categoria_electrica_raw": categoria_electrica_raw,
        "fabricante_itv": fabricante_itv,
        "tipo_alimentacion_itv": tipo_alimentacion_itv,
        "titular_tipo": titular_tipo,
        "es_renting": es_renting,
        "tecnologia_grupo": tecnologia_grupo,
        "es_universo_estudio": es_universo,
        "cilindrada_cc": cilindrada_cc,
        "potencia_cvf": potencia_cvf,
        "tara_kg": tara_kg,
        "peso_max_kg": peso_max_kg,
        "num_plazas": num_plazas,
        "kw_itv": kw_itv,
        "co2_gr_km": co2_gr_km,
        "consumo_wh_km": consumo_wh_km,
        "autonomia_electrica_km": autonomia_electrica_km,
    }
    return registro, errores_fecha
