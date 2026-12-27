"""
Módulo de Definición de Layout Oficial MATRABA - Proyecto 'Impulso Coche Eléctrico España'
Fase 2: Diccionario de 69 Campos Oficiales (Tabla 1) y Catálogo de Códigos (Anexo I).
"""

from pathlib import Path
import sys
import csv
import json
import importlib

# Garantizar salida UTF-8 en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración centralizada
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")
DIR_CONFIG = config_module.DIR_CONFIG

# =============================================================================
# 1. DEFINICIÓN OFICIAL DE LOS 69 CAMPOS DE LA TABLA 1 (MATRICULACIONES_MATRABA)
# =============================================================================
# Cada tupla contiene: (numero, nombre, longitud, tipo_dato, descripcion, formato)
CAMPOS_TABLA_1 = [
    (1, "FEC_MATRICULA", 8, "CHAR(8)", "Fecha de matriculación del vehículos", "DATE. Formato: DDMMYYYY"),
    (2, "COD_CLASE_MAT", 1, "CHAR(1)", "Código de clase de matrícula", "(Ver anexo I)"),
    (3, "FEC_TRAMITACION", 8, "CHAR(8)", "Fecha de tramitación que corresponde con la fecha de transferencia del vehículo", "DATE. Formato: DDMMYYYY"),
    (4, "MARCA_ITV", 30, "CHAR(30)", "Descripción de la marca del vehículo", ""),
    (5, "MODELO_ITV", 22, "CHAR(22)", "Modelo del vehículo", ""),
    (6, "COD_PROCEDENCIA_ITV", 1, "CHAR(1)", "Código de la procedencia del vehículo", "(Ver anexo I)"),
    (7, "BASTIDOR_ITV", 21, "CHAR(21)", "Ocho primeros caracteres del Bastidor del vehículo. El resto se completa con *", ""),
    (8, "COD_TIPO", 2, "CHAR(2)", "Código del tipo de vehículo", "(Ver anexo I)"),
    (9, "COD_PROPULSION_ITV", 1, "CHAR(1)", "Código del tipo de propulsión", "(Ver anexo I)"),
    (10, "CILINDRADA_ITV", 5, "CHAR(5)", "Cilindrada del vehículo", "DECIMAL(5,0), FORMAT 'ZZZZ9'"),
    (11, "POTENCIA_ITV", 6, "CHAR(6)", "Potencia fiscal del vehículo. En CVF. Redondeado a la segunda cifra decimal (3 enteros, 2 decimales)", "DECIMAL(5,2), FORMAT 'ZZ9.99'"),
    (12, "TARA", 6, "CHAR(6)", "Tara del vehículo (peso del vehículo). La carga útil será peso_max - tara", "DECIMAL(7,0), FORMAT 'ZZZZ9'"),
    (13, "PESO_MAX", 6, "CHAR(6)", "Peso máximo del vehículo", "DECIMAL(7,0), FORMAT 'ZZZZZ9'"),
    (14, "NUM_PLAZAS", 3, "CHAR(3)", "Número de plazas de un vehículo", "INTEGER, FORMAT 'ZZ9'"),
    (15, "IND_PRECINTO", 2, "CHAR(2)", "Indicador de vehículo precintado", "Valores: SI / BLANCO"),
    (16, "IND_EMBARGO", 2, "CHAR(2)", "Indicador de vehículo embargado", "Valores: SI / BLANCO"),
    (17, "NUM_TRANSMISIONES", 2, "CHAR(2)", "Número de transmisiones que ha tenido el vehículo", "INTEGER, FORMAT '99'"),
    (18, "NUM_TITULARES", 2, "CHAR(2)", "Número de titulares del vehículo", "INTEGER, FORMAT '99'"),
    (19, "LOCALIDAD_VEHICULO", 24, "CHAR(24)", "Localidad del domicilio del vehículo", ""),
    (20, "COD_PROVINCIA_VEH", 2, "CHAR(2)", "Código de la provincia donde está domiciliado el vehículo", "(Ver anexo I)"),
    (21, "COD_PROVINCIA_MAT", 2, "CHAR(2)", "Código de la provincia donde fue matriculado el vehículo", "(Ver anexo I)"),
    (22, "CLAVE_TRAMITE", 1, "CHAR(1)", "Código del trámite", "(Ver anexo I)"),
    (23, "FEC_TRAMITE", 8, "CHAR(8)", "Fecha en la que se realizó el trámite", ""),
    (24, "CODIGO_POSTAL", 5, "CHAR(5)", "Código postal donde está domiciliado el vehículo", "INTEGER, FORMAT '99999'"),
    (25, "FEC_PRIM_MATRICULACION", 8, "CHAR(8)", "Fecha de la primera matriculación del vehículo", "DATE. Formato: DDMMYYYY"),
    (26, "IND_NUEVO_USADO", 1, "CHAR(1)", "Indica si el vehículo es nuevo (N) o usado (U) al momento de matriculación", "N / U"),
    (27, "PERSONA_FISICA_JURIDICA", 1, "CHAR(1)", "Si es una persona física o jurídica el titular del vehículo", "Valores: D (Física) / X (Jurídica)"),
    (28, "CODIGO_ITV", 9, "CHAR(9)", "Código ITV", ""),
    (29, "SERVICIO", 3, "CHAR(3)", "Código de servicio del vehículo (nueva versión del campo)", "(Ver anexo I)"),
    (30, "COD_MUNICIPIO_INE_VEH", 5, "CHAR(5)", "Código INE del municipio del domicilio del vehículo", "INTEGER, FORMAT '99999'"),
    (31, "MUNICIPIO", 30, "CHAR(30)", "Nombre del municipio donde está domiciliado el vehículo", ""),
    (32, "KW_ITV", 7, "CHAR(7)", "Potencia neta máxima en KW. Si es nulo el valor será '*******'", "DECIMAL(8,2), FORMAT 'ZZZ9.99'"),
    (33, "NUM_PLAZAS_MAX", 3, "CHAR(3)", "Número de plazas máximo de un vehículo", "INTEGER, FORMAT 'ZZ9'"),
    (34, "CO2_ITV", 5, "CHAR(5)", "Emisiones CO2", "SMALLINT, FORMAT 'ZZZZZ'"),
    (35, "RENTING", 1, "CHAR(1)", "Indica si es vehículo de renting", "S (destinado a renting) / N o blanco (no destinado)"),
    (36, "COD_TUTELA", 1, "CHAR(1)", "Indica si un vehículo está a nombre de un titular menor de edad o con tutela", "N- No / S - Si / Blanco - sin especificar"),
    (37, "COD_POSESION", 1, "CHAR(1)", "Código del tipo de posesión del vehículo (posesión por alguien distinto al titular)", "V- Venta / S - Subasta / Blanco - sin especificar"),
    (38, "IND_BAJA_DEF", 1, "CHAR(1)", "Indicador de baja definitiva del vehículo", "(Ver anexo I)"),
    (39, "IND_BAJA_TEMP", 1, "CHAR(1)", "Indicador de baja temporal del vehículo", "S - baja temporal / N o blanco - no baja"),
    (40, "IND_SUSTRACCION", 1, "CHAR(1)", "Indicador de vehículo robado", "S - denunciado robado / N o blanco - no denunciado"),
    (41, "BAJA_TELEMATICA", 11, "CHAR(11)", "Si es baja telemática 'En desguace'. En caso contrario blancos", "En desguace / blanco"),
    (42, "TIPO_ITV", 25, "CHAR(25)", "Tipo del vehículo", ""),
    (43, "VARIANTE_ITV", 25, "CHAR(25)", "Variante del vehículo", ""),
    (44, "VERSION_ITV", 35, "CHAR(35)", "Versión del vehículo", ""),
    (45, "FABRICANTE_ITV", 70, "CHAR(70)", "Fabricante del vehículo completo o completado", ""),
    (46, "MASA_ORDEN_MARCHA_ITV", 6, "CHAR(6)", "Masa en orden de marcha", ""),
    (47, "MASA_MAXIMA_TECNICA_ADMISIBLE_ITV", 6, "CHAR(6)", "Masa máxima técnicamente admisible", ""),
    (48, "CATEGORIA_HOMOLOGACION_EUROPEA_ITV", 4, "CHAR(4)", "Categoría homologación UE", ""),
    (49, "CARROCERIA", 4, "CHAR(4)", "Carrocería del vehículo", ""),
    (50, "PLAZAS_PIE", 3, "CHAR(3)", "Número plazas de pié", "FORMAT 'zz9'"),
    (51, "NIVEL_EMISIONES_EURO_ITV", 8, "CHAR(8)", "Nivel emisiones EURO", ""),
    (52, "CONSUMO_WH_KM_ITV", 4, "CHAR(4)", "Consumo energía eléctrica", "FORMAT 'zz9'"),
    (53, "CLASIFICACION_REGLAMENTO_VEHICULOS_ITV", 4, "CHAR(4)", "Clasificación Anexo II RD 2822", ""),
    (54, "CATEGORIA_VEHICULO_ELECTRICO", 4, "CHAR(4)", "Categoría de vehículo eléctrico", "BEV/PHEV/REEV/HEV"),
    (55, "AUTONOMIA_VEHICULO_ELECTRICO", 6, "CHAR(6)", "Autonomía del vehículo eléctrico", ""),
    (56, "MARCA_VEHICULO_BASE", 30, "CHAR(30)", "Marca del vehículo base", ""),
    (57, "FABRICANTE_VEHICULO_BASE", 50, "CHAR(50)", "Fabricante del vehículo base", ""),
    (58, "TIPO_VEHICULO_BASE", 35, "CHAR(35)", "Tipo del vehículo base", ""),
    (59, "VARIANTE_VEHICULO_BASE", 25, "CHAR(25)", "Variante del vehículo base", ""),
    (60, "VERSION_VEHICULO_BASE", 35, "CHAR(35)", "Versión del vehículo base", ""),
    (61, "DISTANCIA_EJES_12_ITV", 4, "CHAR(4)", "Distancia entre ejes 1-2", "FORMAT 'zz9'"),
    (62, "VIA_ANTERIOR_ITV", 4, "CHAR(4)", "Vía anterior en mm", ""),
    (63, "VIA_POSTERIOR_ITV", 4, "CHAR(4)", "Vía posterior en mm", ""),
    (64, "TIPO_ALIMENTACION_ITV", 1, "CHAR(1)", "Tipo de alimentación (M= monocombustible, B= bicombustible, F= flexicombustible)", "M / B / F"),
    (65, "CONTRASEÑA_HOMOLOGACION_ITV", 25, "CHAR(25)", "Contraseña de homologación", ""),
    (66, "ECO_INNOVACION_ITV", 1, "CHAR(1)", "Eco innovación (S= SI, N= NO. En blanco hasta definir por UE)", "S / N / blanco"),
    (67, "REDUCCION_ECO_ITV", 4, "CHAR(4)", "Reducción eco UE (En blanco hasta definir por UE)", ""),
    (68, "CODIGO_ECO_ITV", 25, "CHAR(25)", "Código eco UE (En blanco hasta definir por UE)", ""),
    (69, "FEC_PROCESO", 8, "CHAR(8)", "Fecha en la que grabó el proceso de la operación (matriculación, baja o transferencia)", "DATE, FORMAT 'DDMMYYYY'")
]


def construir_layout() -> list[dict]:
    """
    Calcula acumulativamente start (base 0) y end a partir de las longitudes de Tabla 1.
    Verifica matemáticamente que len == 69, end == 714 y que no existan solapes ni huecos.
    """
    layout = []
    current_offset = 0

    for num, nombre, longitud, tipo_dato, desc, fmt in CAMPOS_TABLA_1:
        start = current_offset
        end = current_offset + longitud
        layout.append({
            "numero": num,
            "nombre": nombre,
            "longitud": longitud,
            "start": start,
            "end": end,
            "tipo_dato": tipo_dato,
            "formato": fmt,
            "descripcion": desc
        })
        current_offset = end

    # Validaciones estrictas de consistencia matemática
    assert len(layout) == 69, f"El layout debe tener exactamente 69 campos, tiene {len(layout)}"
    assert sum(c["longitud"] for c in layout) == 714, f"La suma de longitudes debe ser 714, es {sum(c['longitud'] for c in layout)}"
    assert layout[0]["start"] == 0, f"El primer campo debe iniciar en offset 0, inicia en {layout[0]['start']}"
    assert layout[-1]["end"] == 714, f"El último campo debe terminar en 714, termina en {layout[-1]['end']}"

    for i in range(1, len(layout)):
        assert layout[i]["start"] == layout[i - 1]["end"], (
            f"Discontinuidad detectada entre campo {layout[i-1]['nombre']} "
            f"(end={layout[i-1]['end']}) y {layout[i]['nombre']} (start={layout[i]['start']})"
        )

    return layout


# =============================================================================
# 2. DEFINICIÓN OFICIAL DE TABLAS DE CÓDIGOS DEL ANEXO I
# =============================================================================
def construir_codigos_anexo_i() -> dict:
    """Construye las tablas de códigos oficiales del Anexo I del diccionario DGT."""
    return {
        "COD_CLASE_MAT": {
            "0": "Ordinaria",
            "1": "Turística",
            "2": "Remolque",
            "3": "Diplomática",
            "4": "Reservada",
            "5": "Vehículo especial",
            "6": "Ciclomotor",
            "7": "Transporte Temporal",
            "8": "Histórica"
        },
        "COD_PROCEDENCIA": {
            "0": "Fabricación Nacional",
            " ": "Fabricación Nacional",
            "": "Fabricación Nacional",
            "1": "Importación no comunitaria",
            "2": "Subasta",
            "3": "Importación U.E"
        },
        "COD_TIPO": {
            "0": "SIN ESPECIFICAR",
            " ": "SIN ESPECIFICAR",
            "": "SIN ESPECIFICAR",
            "00": "CAMIÓN",
            "01": "CAMIÓN PLATAFORMA",
            "02": "CAMIÓN CAJA",
            "03": "CAMIÓN FURGÓN",
            "04": "CAMIÓN BOTELLERO",
            "05": "CAMIÓN CISTERNA",
            "06": "CAMIÓN JAULA",
            "07": "CAMIÓN FRIGORÍFICO",
            "08": "CAMIÓN TALLER",
            "09": "CAMIÓN PARA CANTERA",
            "0A": "CAMIÓN PORTAVEHÍCULOS",
            "0B": "CAMIÓN MIXTO",
            "0C": "CAMIÓN PORTACONTENEDORES",
            "0D": "CAMIÓN BASURERO",
            "0E": "CAMIÓN ISOTERMO",
            "0F": "CAMIÓN SILO",
            "0G": "VEHICULO MIXTO ADAPTABLE",
            "10": "CAMIÓN ARTICULADO",
            "11": "CAMIÓN ARTICULADO PLATAFORMA",
            "12": "CAMIÓN ARTICULADO CAJA",
            "13": "CAMIÓN ARTICULADO FURGÓN",
            "14": "CAMIÓN ARTICULADO BOTELLERO",
            "15": "CAMIÓN ARTICULADO CISTERNA",
            "16": "CAMIÓN ARTICULADO JAULA",
            "17": "CAMIÓN ARTICULADO FRIGORÍFICO",
            "18": "CAMIÓN ARTICULADO TALLER",
            "19": "CAMIÓN ARTICULADO PARA CANTERA",
            "1A": "CAMIÓN ARTICULADO VIVIENDA O CARAVANA",
            "1C": "CAMIÓN ARTICULADO HORMIGONERA",
            "1D": "CAMIÓN ARTICULADO VOLQUETE",
            "1E": "CAMIÓN ARTICULADO GRÚA",
            "1F": "CAMIÓN ARTICULADO CONTRA INCENDIOS",
            "20": "FURGONETA",
            "21": "FURGONETA MIXTA",
            "22": "AMBULANCIA",
            "23": "COCHE FÚNEBRE",
            "24": "CAMIONETA",
            "25": "TODO TERRENO",
            "30": "AUTOBÚS",
            "31": "AUTOBÚS ARTICULADO",
            "32": "AUTOBÚS MIXTO",
            "33": "BIBLIOBÚS",
            "34": "AUTOBÚS LABORATORIO",
            "35": "AUTOBÚS TALLER",
            "36": "AUTOBÚS SANITARIO",
            "40": "TURISMO",
            "50": "MOTOCICLETA DE 2 RUEDAS SIN SIDECAR",
            "51": "MOTOCICLETA CON SIDECAR",
            "52": "MOTOCARRO",
            "53": "AUTOMÓVIL DE 3 RUEDAS",
            "54": "CUATRICICLO PESADO",
            "60": "COCHE DE INVÁLIDO",
            "70": "VEHÍCULO ESPECIAL",
            "71": "PALA CARGADORA",
            "72": "PALA EXCAVADORA",
            "73": "CARRETILLA ELEVADORA",
            "74": "MONIVELADORA",
            "75": "COMPACTADORA",
            "76": "APISONADORA",
            "77": "GIROGRAVILLADORA",
            "78": "MACHACADORA",
            "79": "QUITANIEVES",
            "7A": "VIVIENDA",
            "7B": "BARREDORA",
            "7C": "HORMIGONERA",
            "7D": "VOLQUETE DE CANTERAS",
            "7E": "GRÚA",
            "7F": "SERVICIO CONTRA INCENDIOS",
            "7G": "ASPIRADORA DE FANGOS",
            "7H": "MOTOCULTOR",
            "7I": "MAQUINARIA AGRÍCOLA AUTOMOTRIZ",
            "7J": "PALA CARGADORA-RETROEXCAVADORA",
            "7K": "TREN HASTA 160 PLAZAS",
            "80": "TRACTOR",
            "81": "TRACTOCAMIÓN",
            "82": "TRACTOCARRO",
            "90": "CICLOMOTOR DE 2 RUEDAS",
            "91": "CICLOMOTOR DE 3 RUEDAS",
            "92": "CUATRICICLO LIGERO",
            "EX": "EXTRANJERO",
            "R0": "REMOLQUE",
            "R1": "REMOLQUE PLATAFORMA",
            "R2": "REMOLQUE CAJA",
            "R3": "REMOLQUE FURGÓN",
            "R4": "REMOLQUE BOTELLERO",
            "R5": "REMOLQUE CISTERNA",
            "R6": "REMOLQUE JAULA",
            "R7": "REMOLQUE FRIGORÍFICO",
            "R8": "REMOLQUE TALLER",
            "R9": "REMOLQUE PARA CANTERAS",
            "RA": "REMOLQUE VIVIENDA O CARAVANA",
            "RB": "REMOLQUE DE VIAJEROS O DE AUTOBÚS",
            "RC": "REMOLQUE HORMIGONERA",
            "RD": "REMOLQUE VOLQUETE DE CANTERA",
            "RE": "REMOLQUE DE GRÚA",
            "RF": "REMOLQUE CONTRA INCENDIOS",
            "RH": "MAQ.AGRÍCOLA ARRASTRADA DE 2 EJES",
            "S0": "SEMIRREMOLQUE",
            "S1": "SEMIRREMOLQUE PLATAFORMA",
            "S2": "SEMIRREMOLQUE CAJA",
            "S3": "SEMIRREMOLQUE FURGÓN",
            "S4": "SEMIRREMOLQUE BOTELLERO",
            "S5": "SEMIRREMOLQUE CISTERNA",
            "S6": "SEMIRREMOLQUE JAULA",
            "S7": "SEMIRREMOLQUE FRIGORÍFICO",
            "S8": "SEMIRREMOLQUE TALLER",
            "S9": "SEMIRREMOLQUE CANTERA",
            "SA": "SEMIRREMOLQUE VIVIENDA O CARAVANA",
            "SB": "SEMIRREMOLQUE VIAJEROS O AUTOBÚS",
            "SC": "SEMIRREMOLQUE HORMIGONERA",
            "SD": "SEMIRREMOLQUE VOLQUETE DE CANTERA",
            "SE": "SEMIRREMOLQUE GRÚA",
            "SF": "SEMIRREMOLQUE CONTRA INCENDIOS",
            "SH": "MAQ.AGRICOLA ARRASTRADA DE 1 EJE"
        },
        "COD_PROPULSION": {
            "0": "Gasolina",
            "1": "Diesel",
            "2": "Eléctrico",
            "3": "Otros",
            "4": "Butano",
            "5": "Solar",
            "6": "Gas Licuado de Petróleo",
            "7": "Gas Natural Comprimido",
            "8": "Gas Natural Licuado",
            "9": "Hidrógeno",
            "A": "Biometano",
            "B": "Etanol",
            "C": "Biodiesel"
        },
        "COD_PROVINCIA_VEH": {
            "A": "Alicante/Alacant", "AB": "Albacete", "AL": "Almería", "AV": "Ávila",
            "B": "Barcelona", "BA": "Badajoz", "BI": "Bizkaia", "BU": "Burgos",
            "C": "Coruña (A)", "CA": "Cádiz", "CC": "Cáceres", "CE": "Ceuta",
            "CO": "Córdoba", "CR": "Ciudad Real", "CS": "Castellón/Castelló", "CU": "Cuenca",
            "DS": "Desconocido", "EX": "Extranjero", "GC": "Palmas (Las)", "GI": "Girona",
            "GR": "Granada", "GU": "Guadalajara", "H": "Huelva", "HU": "Huesca",
            "IB": "Balears (Illes)", "J": "Jaén", "L": "Lleida", "LE": "León",
            "LO": "Rioja (La)", "LU": "Lugo", "M": "Madrid", "MA": "Málaga",
            "ML": "Melilla", "MU": "Murcia", "NA": "Navarra", "O": "Asturias",
            "OU": "Ourense", "P": "Palencia", "PO": "Pontevedra", "S": "Cantabria",
            "SA": "Salamanca", "SE": "Sevilla", "SG": "Segovia", "SO": "Soria",
            "SS": "Gipuzkoa", "T": "Tarragona", "TE": "Teruel", "TF": "Santa Cruz de Tenerife",
            "TO": "Toledo", "V": "Valencia/València", "VA": "Valladolid", "VI": "Araba/Álava",
            "Z": "Zaragoza", "ZA": "Zamora"
        },
        "COD_PROVINCIA_MAT": {
            "A": "Alicante/Alacant", "AB": "Albacete", "AL": "Almería", "AV": "Ávila",
            "B": "Barcelona", "BA": "Badajoz", "BI": "Bizkaia", "BU": "Burgos",
            "C": "Coruña (A)", "CA": "Cádiz", "CC": "Cáceres", "CE": "Ceuta",
            "CO": "Córdoba", "CR": "Ciudad Real", "CS": "Castellón/Castelló", "CU": "Cuenca",
            "DS": "Desconocido", "EX": "Extranjero", "GC": "Palmas (Las)", "GI": "Girona",
            "GR": "Granada", "GU": "Guadalajara", "H": "Huelva", "HU": "Huesca",
            "IB": "Balears (Illes)", "J": "Jaén", "L": "Lleida", "LE": "León",
            "LO": "Rioja (La)", "LU": "Lugo", "M": "Madrid", "MA": "Málaga",
            "ML": "Melilla", "MU": "Murcia", "NA": "Navarra", "O": "Asturias",
            "OU": "Ourense", "P": "Palencia", "PO": "Pontevedra", "S": "Cantabria",
            "SA": "Salamanca", "SC": "Servicios Centrales", "SE": "Sevilla", "SG": "Segovia",
            "SO": "Soria", "SS": "Gipuzkoa", "T": "Tarragona", "TE": "Teruel",
            "TF": "Santa Cruz de Tenerife", "TO": "Toledo", "V": "Valencia/València",
            "VA": "Valladolid", "VI": "Araba/Álava", "Z": "Zaragoza", "ZA": "Zamora"
        },
        "CLAVE_TRAMITE": {
            "1": "Matriculación ordinaria y de ciclomotores",
            "2": "Transferencia",
            "3": "Baja definitiva (excluidos Plan Renove, Exportación y Tránsito)",
            "4": "Baja definitiva por Plan Renove",
            "5": "Rematriculación",
            "6": "Baja temporal",
            "7": "Baja definitiva por Exportación y por Tránsito comunitario",
            "8": "Matriculación vehículo especial",
            "9": "Matriculación temporal",
            "A": "Prorroga matrícula temporal",
            "B": "Paso de matrícula temporal a definitiva"
        },
        "SERVICIO": {
            "A00": "Público PUBL-Sin especificar",
            "A01": "Público PUBL-Alquiler sin conductor",
            "A02": "Público PUBL-Alquiler con conductor",
            "A03": "Público PUBL-Aprendizaje de conducción",
            "A04": "Público PUBL-Taxi",
            "A05": "Público PUBL-Auxilio en carretera",
            "A07": "Público PUBL-Ambulancia",
            "A08": "Público PUBL-Funerario",
            "A09": "Particular PART-Obras",
            "A10": "Público PUBL-Mercancías peligrosas",
            "A11": "Público PUBL-Basurero",
            "A12": "Público PUBL-Transporte escolar",
            "A13": "Público PUBL-Policía",
            "A14": "Público PUBL-Bomberos",
            "A15": "Público PUBL-Protección civil y salvamento",
            "A16": "Público PUBL-Defensa",
            "A18": "Público PUBL-Actividad económica",
            "A20": "Público PUBL-Mercancías perecederas",
            "B00": "Particular PART-Sin especificar",
            "B06": "Particular PART-Agrícola",
            "B07": "Particular PART-Sin especificar",
            "B09": "Particular PART-Obras",
            "B17": "Particular PART-Vivienda",
            "B18": "Público PART-Actividad económica",
            "B19": "Particular PART-Recreativo",
            "B21": "Particular PART-Vehículo para ferias"
        },
        "IND_BAJA_DEF": {
            "0": "Desguace",
            "1": "Agotamiento",
            "2": "Antigüedad",
            "3": "Renovación del parque",
            "4": "Otros motivos",
            "5": "R.D.L 4/1994, R.D.L 10/1994, R.D.L 4/1997",
            "7": "Voluntaria",
            "8": "Exportación",
            "9": "Transito comunitario",
            "A": "De oficio por abandono",
            "B": "De oficio por seguridad",
            "C": "Por Tratamiento Residual"
        },
        "CATEGORIA_VEHICULO_ELECTRICO": {
            "PHEV": "Eléctrico Enchufable",
            "REEV": "Eléctrico de Autonomía Extendida",
            "HEV": "Eléctrico Híbrido",
            "BEV": "Eléctrico de Batería"
        }
    }


def exportar_layout_y_codigos():
    """Genera config/diccionario_matraba.csv y config/codigos_matraba.json."""
    layout = construir_layout()
    codigos = construir_codigos_anexo_i()

    DIR_CONFIG.mkdir(parents=True, exist_ok=True)
    csv_path = DIR_CONFIG / "diccionario_matraba.csv"
    json_path = DIR_CONFIG / "codigos_matraba.json"

    # Exportar CSV de Layout
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["numero", "nombre", "longitud", "start", "end", "tipo_dato", "formato", "descripcion"]
        )
        writer.writeheader()
        writer.writerows(layout)

    # Exportar JSON de Tablas de Códigos
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(codigos, f, ensure_ascii=False, indent=2)

    # Resumen por consola
    print("=" * 90)
    print("FASE 2: CONSTRUCCIÓN DEL LAYOUT OFICIAL MATRABA Y TABLAS DEL ANEXO I (DGT)")
    print("=" * 90)
    print(f"Total campos procesados        : {len(layout)}")
    print(f"Suma acumulada de longitudes   : {sum(c['longitud'] for c in layout)} caracteres")
    print(f"Rango de índices (base 0)      : [0 : {layout[-1]['end']}]")
    print(f"Continuidad estructural        : [OK] 100% contigua (start[i] == end[i-1], 0 solapes, 0 huecos)")
    print("-" * 90)
    print("POSICIONES DE LOS CAMPOS CRÍTICOS ANALÍTICOS (CALCULADAS MATEMÁTICAMENTE):")
    campos_clave = [
        "FEC_MATRICULA", "MARCA_ITV", "MODELO_ITV", "COD_TIPO", "COD_PROPULSION_ITV",
        "CLAVE_TRAMITE", "IND_NUEVO_USADO", "PERSONA_FISICA_JURIDICA", "SERVICIO",
        "RENTING", "CONSUMO_WH_KM_ITV", "CATEGORIA_VEHICULO_ELECTRICO",
        "AUTONOMIA_VEHICULO_ELECTRICO", "FEC_PROCESO"
    ]
    dict_layout = {c["nombre"]: c for c in layout}
    for nombre in campos_clave:
        c = dict_layout[nombre]
        print(f"  * #{c['numero']:02d} {c['nombre']:<32} : [{c['start']:>3d} : {c['end']:>3d}] (longitud {c['longitud']:>2d})")

    print("-" * 90)
    print("TABLAS OFICIALES DE CÓDIGOS REGISTRADAS (ANEXO I):")
    for nombre_tabla, valores in codigos.items():
        print(f"  * {nombre_tabla:<30} : {len(valores):>3d} categorías")

    print("-" * 90)
    print(f"Archivos guardados exitosamente:")
    print(f"  -> {csv_path.resolve()} ({csv_path.stat().st_size:,} bytes)")
    print(f"  -> {json_path.resolve()} ({json_path.stat().st_size:,} bytes)")
    print("=" * 90)

    return layout, codigos


if __name__ == "__main__":
    exportar_layout_y_codigos()
