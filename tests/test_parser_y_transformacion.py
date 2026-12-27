"""
Tests Unitarios de Parser y Transformación de Variables MATRABA
Fase 4: Validación de normalización categórica, reglas de negocio, nulos numéricos y fechas.
"""

import sys
import datetime
import importlib
from pathlib import Path
import pytest

# Cargar módulo de transformación
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
tv = importlib.import_module("07_transformar_variables")


# =============================================================================
# 1. PRUEBAS DE NORMALIZACIÓN DE TITULAR (PERSONA_FISICA_JURIDICA)
# =============================================================================

def test_titular_tipo_fisica():
    assert tv.normalizar_titular_tipo("D") == "FISICA"
    assert tv.normalizar_titular_tipo("d ") == "FISICA"


def test_titular_tipo_juridica():
    assert tv.normalizar_titular_tipo("X") == "JURIDICA"
    assert tv.normalizar_titular_tipo(" x") == "JURIDICA"


def test_titular_tipo_unknown_y_nunca_imputar():
    # NUNCA imputar vacíos o anómalos a persona física ('D')
    assert tv.normalizar_titular_tipo("") == "UNKNOWN"
    assert tv.normalizar_titular_tipo(" ") == "UNKNOWN"
    assert tv.normalizar_titular_tipo(None) == "UNKNOWN"
    assert tv.normalizar_titular_tipo("Z") == "UNKNOWN"
    assert tv.normalizar_titular_tipo("1") == "UNKNOWN"


# =============================================================================
# 2. PRUEBAS DE NORMALIZACIÓN DE RENTING
# =============================================================================

def test_es_renting_afirmativo():
    assert tv.normalizar_es_renting("S") == "S"
    assert tv.normalizar_es_renting(" s ") == "S"


def test_es_renting_negativo_segun_manual_dgt():
    # Según manual oficial DGT: 'S' es destinado a renting; 'N o blanco' es no destinado
    assert tv.normalizar_es_renting("N") == "N"
    assert tv.normalizar_es_renting("") == "N"
    assert tv.normalizar_es_renting(" ") == "N"
    assert tv.normalizar_es_renting(None) == "N"


def test_es_renting_anomalo():
    assert tv.normalizar_es_renting("X") == "UNKNOWN"
    assert tv.normalizar_es_renting("9") == "UNKNOWN"


# =============================================================================
# 3. PRUEBAS DE GRUPO TECNOLÓGICO (CATEGORÍA ELÉCTRICA VS. PROPULSIÓN)
# =============================================================================

def test_tecnologia_prioriza_categoria_electrica():
    assert tv.normalizar_tecnologia_grupo("BEV", "0") == "BEV"
    assert tv.normalizar_tecnologia_grupo("PHEV", "1") == "PHEV"
    assert tv.normalizar_tecnologia_grupo("REEV", "0") == "REEV"
    assert tv.normalizar_tecnologia_grupo("HEV", "1") == "HEV"
    assert tv.normalizar_tecnologia_grupo(" bev ", "2") == "BEV"


def test_tecnologia_mapeo_propulsion_cuando_categoria_vacia():
    assert tv.normalizar_tecnologia_grupo("", "0") == "GASOLINA"
    assert tv.normalizar_tecnologia_grupo(None, "1") == "DIESEL"
    assert tv.normalizar_tecnologia_grupo("   ", "2") == "ELECTRICO_SIN_CAT"
    assert tv.normalizar_tecnologia_grupo("", "6") == "GAS_GLP_GNC_GNL"
    assert tv.normalizar_tecnologia_grupo("", "7") == "GAS_GLP_GNC_GNL"
    assert tv.normalizar_tecnologia_grupo("", "8") == "GAS_GLP_GNC_GNL"
    assert tv.normalizar_tecnologia_grupo("", "9") == "HIDROGENO"
    assert tv.normalizar_tecnologia_grupo("", "3") == "OTROS_SIN_CLASIFICAR"
    assert tv.normalizar_tecnologia_grupo("", "") == "OTROS_SIN_CLASIFICAR"
    assert tv.normalizar_tecnologia_grupo("", None) == "OTROS_SIN_CLASIFICAR"


# =============================================================================
# 4. PRUEBAS DEL UNIVERSO DE ESTUDIO (TURISMOS NUEVOS MATRICULACIÓN ORDINARIA)
# =============================================================================

def test_universo_estudio_verdadero():
    assert tv.evaluar_universo_estudio("40", "N", "1") is True
    assert tv.evaluar_universo_estudio(" 40 ", "n", " 1 ") is True


def test_universo_estudio_falso():
    # Usado
    assert tv.evaluar_universo_estudio("40", "U", "1") is False
    # No es turismo (50 = motocicleta)
    assert tv.evaluar_universo_estudio("50", "N", "1") is False
    # No es trámite 1 (2 = transferencia, 9 = temporal)
    assert tv.evaluar_universo_estudio("40", "N", "2") is False
    assert tv.evaluar_universo_estudio("40", "N", "9") is False


# =============================================================================
# 5. PRUEBAS DE CASTING NUMÉRICO Y MANEJO ESTRICTO DE NULOS
# =============================================================================

def test_parsear_int_nulos_y_asteriscos():
    # NUNCA convertir nulos o asteriscos a 0
    assert tv.parsear_int("") is None
    assert tv.parsear_int("   ") is None
    assert tv.parsear_int(None) is None
    assert tv.parsear_int("*******") is None
    assert tv.parsear_int("****") is None
    assert tv.parsear_int("abc") is None


def test_parsear_int_valores_validos():
    assert tv.parsear_int("1999") == 1999
    assert tv.parsear_int("  1760 ") == 1760
    assert tv.parsear_int("0") == 0


def test_parsear_float_nulos_y_asteriscos():
    assert tv.parsear_float("") is None
    assert tv.parsear_float("   ") is None
    assert tv.parsear_float(None) is None
    assert tv.parsear_float("*******") is None


def test_parsear_float_valores_validos():
    assert tv.parsear_float(" 13.31") == pytest.approx(13.31, 0.001)
    assert tv.parsear_float("132.00") == pytest.approx(132.0, 0.001)
    assert tv.parsear_float("0.00") == pytest.approx(0.0, 0.001)


def test_parsear_autonomia_escala_y_nulos():
    # En DGT MATRABA: campo 55 tiene 6 chars con 2 decimales implícitos (ej. 032500 -> 325 km)
    assert tv.parsear_autonomia("032500") == 325
    assert tv.parsear_autonomia("055800") == 558
    assert tv.parsear_autonomia("005780") == 58
    assert tv.parsear_autonomia("000000") == 0
    assert tv.parsear_autonomia("325") == 325
    assert tv.parsear_autonomia("******") is None
    assert tv.parsear_autonomia("") is None
    assert tv.parsear_autonomia(None) is None


# =============================================================================
# 6. PRUEBAS DE FECHAS EN FORMATO DDMMYYYY
# =============================================================================

def test_parsear_fechas_validas():
    f, ok = tv.parsear_fecha_dgt("01042026")
    assert ok is True and f == datetime.date(2026, 4, 1)

    f, ok = tv.parsear_fecha_dgt("29022024")  # 2024 es bisiesto
    assert ok is True and f == datetime.date(2024, 2, 29)

    f, ok = tv.parsear_fecha_dgt("31122025")
    assert ok is True and f == datetime.date(2025, 12, 31)


def test_parsear_fechas_vacias_y_cero():
    f, ok = tv.parsear_fecha_dgt("00000000")
    assert ok is True and f is None

    f, ok = tv.parsear_fecha_dgt("        ")
    assert ok is True and f is None

    f, ok = tv.parsear_fecha_dgt(None)
    assert ok is True and f is None


def test_parsear_fechas_invalidas():
    f, ok = tv.parsear_fecha_dgt("31022026")  # 31 de febrero no existe
    assert ok is False and f is None

    f, ok = tv.parsear_fecha_dgt("99999999")
    assert ok is False and f is None


# =============================================================================
# 7. PRUEBA DE INTEGRACIÓN: LÍNEA SINTÉTICA DE 714 CARACTERES
# =============================================================================

def test_transformar_linea_sintetica():
    # Construir una línea de 714 caracteres exactamente
    line = " " * 714
    # Modificar posiciones clave:
    # 0:8 -> FEC_MATRICULA
    line = "15042026" + line[8:]
    # 91:93 -> COD_TIPO = '40'
    line = line[:91] + "40" + line[93:]
    # 156:157 -> CLAVE_TRAMITE = '1'
    line = line[:156] + "1" + line[157:]
    # 157:165 -> FEC_TRAMITE = '15042026'
    line = line[:157] + "15042026" + line[165:]
    # 178:179 -> IND_NUEVO_USADO = 'N'
    line = line[:178] + "N" + line[179:]
    # 179:180 -> PERSONA_FISICA_JURIDICA = 'X'
    line = line[:179] + "X" + line[180:]
    # 227:234 -> KW_ITV = ' 150.00'
    line = line[:227] + " 150.00" + line[234:]
    # 242:243 -> RENTING = 'S'
    line = line[:242] + "S" + line[243:]
    # 453:457 -> CATEGORIA_VEHICULO_ELECTRICO = 'BEV '
    line = line[:453] + "BEV " + line[457:]
    # 457:463 -> AUTONOMIA_VEHICULO_ELECTRICO = '052000'
    line = line[:457] + "052000" + line[463:]
    # 706:714 -> FEC_PROCESO = '15042026'
    line = line[:706] + "15042026"

    assert len(line) == 714

    reg, errs = tv.transformar_linea_matraba(
        line=line,
        origen_archivo="test_sintetico.txt",
        origen_tipo="MENSUAL",
        origen_linea=2
    )

    assert errs == []
    assert reg["fec_matricula"] == datetime.date(2026, 4, 15)
    assert reg["fec_tramite"] == datetime.date(2026, 4, 15)
    assert reg["fec_proceso"] == datetime.date(2026, 4, 15)
    assert reg["titular_tipo"] == "JURIDICA"
    assert reg["es_renting"] == "S"
    assert reg["tecnologia_grupo"] == "BEV"
    assert reg["es_universo_estudio"] is True
    assert reg["kw_itv"] == pytest.approx(150.0, 0.01)
    assert reg["autonomia_electrica_km"] == 520
