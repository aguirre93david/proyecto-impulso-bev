"""
Test Suite: Validación del Layout Oficial MATRABA (Tabla 1) y Catálogo Anexo I
Proyecto: Impulso Coche Eléctrico España - Fase 2
"""

from pathlib import Path
import csv
import json
import pytest

# Rutas de configuración
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
CSV_LAYOUT = CONFIG_DIR / "diccionario_matraba.csv"
JSON_CODIGOS = CONFIG_DIR / "codigos_matraba.json"


@pytest.fixture(scope="session")
def layout_datos():
    """Carga el CSV del diccionario de campos y devuelve la lista de registros estructurados."""
    assert CSV_LAYOUT.exists(), f"No existe {CSV_LAYOUT}. Ejecute antes src/03_definir_layout_matraba.py."
    with open(CSV_LAYOUT, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        filas = list(reader)

    # Conversión de tipos
    for r in filas:
        r["numero"] = int(r["numero"])
        r["longitud"] = int(r["longitud"])
        r["start"] = int(r["start"])
        r["end"] = int(r["end"])

    return filas


@pytest.fixture(scope="session")
def codigos_anexo():
    """Carga el JSON con las tablas del Anexo I."""
    assert JSON_CODIGOS.exists(), f"No existe {JSON_CODIGOS}. Ejecute antes src/03_definir_layout_matraba.py."
    with open(JSON_CODIGOS, "r", encoding="utf-8") as f:
        return json.load(f)


def test_exactamente_69_campos(layout_datos):
    """Valida que el diccionario contenga exactamente los 69 campos oficiales de Tabla 1."""
    assert len(layout_datos) == 69, f"Se esperaban 69 campos, se encontraron {len(layout_datos)}."


def test_suma_longitudes_y_continuidad(layout_datos):
    """
    Valida:
    1. Suma total de longitudes = 714 caracteres.
    2. Inicio en offset 0 y fin en 714.
    3. Continuidad matemática perfecta sin huecos ni solapes (start[i] == end[i-1]).
    """
    suma_longitudes = sum(c["longitud"] for c in layout_datos)
    assert suma_longitudes == 714, f"La suma de longitudes debe ser 714, es {suma_longitudes}."

    assert layout_datos[0]["start"] == 0, f"El primer campo debe iniciar en 0, inicia en {layout_datos[0]['start']}."
    assert layout_datos[-1]["end"] == 714, f"El último campo debe terminar en 714, termina en {layout_datos[-1]['end']}."

    for i in range(1, len(layout_datos)):
        ant = layout_datos[i - 1]
        act = layout_datos[i]
        assert act["start"] == ant["end"], (
            f"Discontinuidad entre campo {ant['numero']} ({ant['nombre']}, end={ant['end']}) "
            f"y campo {act['numero']} ({act['nombre']}, start={act['start']})."
        )


def test_longitudes_campos_criticos(layout_datos):
    """Valida las longitudes exactas de todos los campos analíticos críticos de la DGT."""
    dic_campos = {c["nombre"]: c for c in layout_datos}

    longitudes_esperadas = {
        "FEC_MATRICULA": 8,
        "MARCA_ITV": 30,
        "MODELO_ITV": 22,
        "COD_TIPO": 2,
        "COD_PROPULSION_ITV": 1,
        "CLAVE_TRAMITE": 1,
        "IND_NUEVO_USADO": 1,
        "PERSONA_FISICA_JURIDICA": 1,
        "SERVICIO": 3,
        "RENTING": 1,
        "CONSUMO_WH_KM_ITV": 4,
        "CATEGORIA_VEHICULO_ELECTRICO": 4,
        "AUTONOMIA_VEHICULO_ELECTRICO": 6,
        "FEC_PROCESO": 8,
    }

    for nombre, long_esp in longitudes_esperadas.items():
        assert nombre in dic_campos, f"Campo crítico {nombre} no encontrado en el diccionario."
        assert dic_campos[nombre]["longitud"] == long_esp, (
            f"Longitud de {nombre}: esperada {long_esp}, obtenida {dic_campos[nombre]['longitud']}."
        )


def test_posiciones_exactas_matematicas_oficiales(layout_datos):
    """
    Valida las posiciones exactas calculadas acumulando matemáticamente
    las longitudes oficiales de la Tabla 1 del documento DGT MATRABA.
    """
    dic_campos = {c["nombre"]: c for c in layout_datos}

    posiciones_matematicas = {
        "FEC_MATRICULA": (0, 8),
        "MARCA_ITV": (17, 47),
        "MODELO_ITV": (47, 69),
        "COD_TIPO": (91, 93),
        "COD_PROPULSION_ITV": (93, 94),
        "CLAVE_TRAMITE": (156, 157),
        "IND_NUEVO_USADO": (178, 179),
        "PERSONA_FISICA_JURIDICA": (179, 180),
        "SERVICIO": (189, 192),
        "RENTING": (242, 243),
        "CONSUMO_WH_KM_ITV": (445, 449),
        "CATEGORIA_VEHICULO_ELECTRICO": (453, 457),
        "AUTONOMIA_VEHICULO_ELECTRICO": (457, 463),
        "FEC_PROCESO": (706, 714),
    }

    for nombre, (start_esp, end_esp) in posiciones_matematicas.items():
        campo = dic_campos[nombre]
        assert campo["start"] == start_esp, (
            f"Start de {nombre}: esperado {start_esp}, obtenido {campo['start']}."
        )
        assert campo["end"] == end_esp, (
            f"End de {nombre}: esperado {end_esp}, obtenido {campo['end']}."
        )


def test_analisis_discrepancia_offsets_antiguos(layout_datos):
    """
    Demostración de ingeniería de datos sobre por qué los offsets de scripts antiguos
    o borradores previos (CLAVE_TRAMITE [145:146], CATEGORIA_VEHICULO_ELECTRICO [426:430])
    presentaban desplazamientos respecto a la Tabla 1 oficial:
    
    1. Si CLAVE_TRAMITE estuviera en [145:146], la suma de los 21 campos anteriores
       tendría que ser 145, cuando la suma matemática oficial es 156 (desfase de 11 caracteres).
    2. La posición [426:430] corresponde en realidad al Campo #48 (CATEGORIA_HOMOLOGACION_EUROPEA_ITV,
       con valores como 'M1', 'N1'), mientras que CATEGORIA_VEHICULO_ELECTRICO es el Campo #54
       ([453:457], con valores como 'BEV', 'PHEV', 'HEV').
    3. La regla estricta de acumulación matemática sobre Tabla 1 garantiza la integridad
       y elimina los falsos positivos y corrimientos detectados en el ETL previo.
    """
    dic_campos = {c["nombre"]: c for c in layout_datos}
    
    # Campo 48 vs Campo 54
    assert dic_campos["CATEGORIA_HOMOLOGACION_EUROPEA_ITV"]["start"] == 426
    assert dic_campos["CATEGORIA_HOMOLOGACION_EUROPEA_ITV"]["end"] == 430

    assert dic_campos["CATEGORIA_VEHICULO_ELECTRICO"]["start"] == 453
    assert dic_campos["CATEGORIA_VEHICULO_ELECTRICO"]["end"] == 457

    # Campo 49 (CARROCERIA) vs Campo 55 (AUTONOMIA_VEHICULO_ELECTRICO)
    assert dic_campos["CARROCERIA"]["start"] == 430
    assert dic_campos["AUTONOMIA_VEHICULO_ELECTRICO"]["start"] == 457


def test_tablas_codigos_anexo_i(codigos_anexo):
    """Valida la integridad de las 10 tablas maestras del Anexo I cargadas en codigos_matraba.json."""
    tablas_requeridas = [
        "COD_CLASE_MAT",
        "COD_PROCEDENCIA",
        "COD_TIPO",
        "COD_PROPULSION",
        "COD_PROVINCIA_VEH",
        "COD_PROVINCIA_MAT",
        "CLAVE_TRAMITE",
        "SERVICIO",
        "IND_BAJA_DEF",
        "CATEGORIA_VEHICULO_ELECTRICO"
    ]

    for tabla in tablas_requeridas:
        assert tabla in codigos_anexo, f"Falta la tabla maestra '{tabla}' en codigos_matraba.json."
        assert len(codigos_anexo[tabla]) > 0, f"La tabla '{tabla}' no tiene categorías definidas."

    # Validar valores canónicos clave
    assert codigos_anexo["COD_TIPO"]["40"] == "TURISMO"
    assert codigos_anexo["COD_PROPULSION"]["2"] == "Eléctrico"
    assert codigos_anexo["CLAVE_TRAMITE"]["1"] == "Matriculación ordinaria y de ciclomotores"
    assert codigos_anexo["CATEGORIA_VEHICULO_ELECTRICO"]["BEV"] == "Eléctrico de Batería"
