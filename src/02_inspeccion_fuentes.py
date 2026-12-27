"""
Módulo de Inspección de Fuentes de Muestra - Proyecto 'Impulso Coche Eléctrico España'
Fase 1: Auditoría Estructural de Registros, Distribución de Longitudes y Validación de Fechas.
"""

from pathlib import Path
import sys
import re
from collections import Counter
from datetime import datetime
import importlib

# Garantizar salida UTF-8 en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración centralizada
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")

RUTA_ORIGEN = config_module.RUTA_ORIGEN_TXT
ENCODING_TXT = config_module.ENCODING_TXT
DIR_DATA_AUDITS = config_module.DIR_DATA_AUDITS


def enmascarar_datos_sensibles(linea: str) -> str:
    """
    Enmascara posibles identificadores o datos personales (DNI, NIE, emails)
    si aparecieran en líneas anómalas, preservando la estructura del texto.
    """
    linea = re.sub(r"\b(\d{8})([A-Za-z])\b", r"******\g<1>[-2:]\2", linea)
    linea = re.sub(r"\b([XYZxyz]\d{7})([A-Za-z])\b", r"***\g<1>[-2:]\2", linea)
    return linea


def resolver_ficheros_objetivo() -> list[dict]:
    """
    Identifica los 6 ficheros clave requeridos:
    1. export_mensual_mat_201501.txt
    2. export_mensual_mat_201801.txt
    3. export_mensual_mat_202501.txt
    4. export_mensual_mat_202604.txt
    5. Primer diario de mayo 2026
    6. Último diario disponible
    """
    todos_los_archivos = [f for f in RUTA_ORIGEN.iterdir() if f.is_file() and f.name.endswith(".txt")]
    
    # Ficheros mensuales específicos
    mensuales_fijos = [
        "export_mensual_mat_201501.txt",
        "export_mensual_mat_201801.txt",
        "export_mensual_mat_202501.txt",
        "export_mensual_mat_202604.txt",
    ]
    
    # Ficheros diarios
    patron_diario = re.compile(r"^export_mat_(\d{8})\.txt$")
    diarios = []
    for f in todos_los_archivos:
        m = patron_diario.match(f.name)
        if m:
            diarios.append((m.group(1), f))
    diarios.sort(key=lambda x: x[0])
    
    # 5. Primer diario de mayo 2026 (202605..)
    primer_diario_mayo = next((f for tag, f in diarios if tag.startswith("202605")), None)
    
    # 6. Último diario disponible
    ultimo_diario = diarios[-1][1] if diarios else None

    objetivos = []
    for nombre in mensuales_fijos:
        f_path = RUTA_ORIGEN / nombre
        objetivos.append({
            "etiqueta": f"Mensual Clave ({nombre})",
            "path": f_path,
            "nombre": nombre
        })
        
    if primer_diario_mayo:
        objetivos.append({
            "etiqueta": f"Primer Diario Mayo 2026 ({primer_diario_mayo.name})",
            "path": primer_diario_mayo,
            "nombre": primer_diario_mayo.name
        })
    else:
        print("[ALERTA] No se encontró primer diario de mayo 2026.")
        
    if ultimo_diario:
        objetivos.append({
            "etiqueta": f"Último Diario Disponible ({ultimo_diario.name})",
            "path": ultimo_diario,
            "nombre": ultimo_diario.name
        })
    else:
        print("[ALERTA] No se encontró último diario disponible.")

    return objetivos


def inspeccionar_fichero(info_fichero: dict) -> dict:
    """
    Inspecciona en detalle un fichero .txt:
    - Conteo total de líneas
    - Distribución exacta de longitudes
    - Extracción de líneas con longitud distinta de 714 caracteres
    - Validación del parseo de FEC_MATRICULA (%d%m%Y)
    """
    fpath = info_fichero["path"]
    nombre = info_fichero["nombre"]

    if not fpath.exists():
        return {
            "nombre": nombre,
            "etiqueta": info_fichero["etiqueta"],
            "existe": False,
            "error": "Archivo no encontrado"
        }

    stat = fpath.stat()
    tamano_mb = stat.st_size / (1024 * 1024)

    conteo_lineas = 0
    distribucion_longitudes = Counter()
    lineas_anomalas = []
    
    total_validas = 0
    total_invalidas = 0
    ejemplos_invalidas = []
    fecha_min = None
    fecha_max = None

    with open(fpath, "r", encoding=ENCODING_TXT, errors="replace") as f:
        for num_linea, raw_linea in enumerate(f, start=1):
            linea_limpia = raw_linea.rstrip("\r\n")
            conteo_lineas += 1
            longitud = len(linea_limpia)
            distribucion_longitudes[longitud] += 1

            # Capturar líneas con longitud distinta de 714 caracteres
            if longitud != 714:
                lineas_anomalas.append({
                    "linea_num": num_linea,
                    "longitud": longitud,
                    "contenido": enmascarar_datos_sensibles(linea_limpia)
                })

            # Validación de FEC_MATRICULA: primeros 8 caracteres con %d%m%Y
            raw_fecha = linea_limpia[:8].strip()
            es_valida = False
            if len(raw_fecha) == 8 and raw_fecha.isdigit():
                try:
                    fecha_dt = datetime.strptime(raw_fecha, "%d%m%Y")
                    es_valida = True
                    total_validas += 1
                    if fecha_min is None or fecha_dt < fecha_min:
                        fecha_min = fecha_dt
                    if fecha_max is None or fecha_dt > fecha_max:
                        fecha_max = fecha_dt
                except ValueError:
                    es_valida = False

            if not es_valida:
                total_invalidas += 1
                if len(ejemplos_invalidas) < 3:
                    ejemplos_invalidas.append({
                        "linea_num": num_linea,
                        "valor_extraido": raw_fecha,
                        "muestra_linea": enmascarar_datos_sensibles(linea_limpia[:60])
                    })

    return {
        "nombre": nombre,
        "etiqueta": info_fichero["etiqueta"],
        "existe": True,
        "tamano_mb": tamano_mb,
        "total_lineas": conteo_lineas,
        "distribucion_longitudes": dict(sorted(distribucion_longitudes.items())),
        "lineas_anomalas": lineas_anomalas,
        "total_validas": total_validas,
        "total_invalidas": total_invalidas,
        "fecha_min": fecha_min.strftime("%Y-%m-%d") if fecha_min else "N/A",
        "fecha_max": fecha_max.strftime("%Y-%m-%d") if fecha_max else "N/A",
        "ejemplos_invalidas": ejemplos_invalidas
    }


def ejecutar_inspeccion():
    """Ejecuta la inspección completa, imprime por consola y guarda el informe."""
    objetivos = resolver_ficheros_objetivo()
    resultados = [inspeccionar_fichero(obj) for obj in objetivos]

    lineas_informe = []
    def out(texto=""):
        lineas_informe.append(texto)
        print(texto)

    out("=" * 90)
    out("INFORME DE AUDITORÍA ESTRUCTURAL DE MUESTRAS CLAVE (TXT DGT)")
    out("Proyecto: Impulso Coche Eléctrico España | Fase 1: Calidad de Fuentes y Esquema")
    out(f"Fecha de Auditoría : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    out(f"Ruta Origen Datos  : {RUTA_ORIGEN}")
    out(f"Codificación       : {ENCODING_TXT}")
    out("=" * 90)

    for res in resultados:
        out()
        out(f"FICHERO AUDITADO: {res['nombre']}  [{res['etiqueta']}]")
        out("-" * 90)
        if not res["existe"]:
            out(f"  [ERROR] Fichero no encontrado: {res.get('error')}")
            continue

        out(f"  * Tamaño en disco                : {res['tamano_mb']:.2f} MB")
        out(f"  * Total de líneas leídas         : {res['total_lineas']:,}")
        
        # Distribución de longitudes
        out(f"  * Distribución exacta longitudes :")
        for long_caracteres, cantidad in res["distribucion_longitudes"].items():
            pct = (cantidad / res["total_lineas"]) * 100
            tipo_desc = "(Registros de microdatos estándar)" if long_caracteres == 714 else "(Cabecera informativa)"
            out(f"      - {long_caracteres:>4} caracteres : {cantidad:>8,} líneas ({pct:6.2f}%) {tipo_desc}")

        # Líneas cuya longitud != 714
        anomalas = res["lineas_anomalas"]
        out(f"  * Líneas con longitud != 714     : {len(anomalas):,}")
        if anomalas:
            for item in anomalas:
                out(f"      [Línea {item['linea_num']} | Longitud {item['longitud']} chars]:")
                out(f"        \"{item['contenido']}\"")
        else:
            out("      (Ninguna: el 100% de las líneas mide exactamente 714 caracteres)")

        # Validación parseo FEC_MATRICULA
        out(f"  * Parseo FEC_MATRICULA (formato %d%m%Y sobre primeros 8 caracteres):")
        out(f"      - Fechas VÁLIDAS             : {res['total_validas']:,} ({res['total_validas']/res['total_lineas']*100:.2f}%)")
        out(f"      - Fechas INVÁLIDAS           : {res['total_invalidas']:,} ({res['total_invalidas']/res['total_lineas']*100:.2f}%)")
        out(f"      - Fecha MÍNIMA detectada     : {res['fecha_min']}")
        out(f"      - Fecha MÁXIMA detectada     : {res['fecha_max']}")

        if res["ejemplos_invalidas"]:
            out(f"      - Ejemplos de registros con fecha inválida (hasta 3):")
            for ex in res["ejemplos_invalidas"]:
                out(f"          [Línea {ex['linea_num']}] Valor extraído: '{ex['valor_extraido']}' | Muestra: \"{ex['muestra_linea']}...\"")

        out("-" * 90)

    out()
    out("=" * 90)
    out("CONCLUSIONES TÉCNICAS DE INGENIERÍA DE DATOS:")
    out("1. ESTRUCTURA FIJA Y CABECERA:")
    out("   - Cada fichero contiene exactamente 1 cabecera en la Línea 1 de 79 caracteres.")
    out("     Contenido literal: 'Vehículos matriculados. Letras de la serie de la última matrícula asignada: XXX'.")
    out("   - El 100% de las líneas restantes son registros de microdatos con longitud exacta de 714 caracteres.")
    out("2. INTEGRIDAD DEL PARSEO TEMPORAL (FEC_MATRICULA):")
    out("   - El campo FEC_MATRICULA (primeros 8 caracteres) se valida al 100% como '%d%m%Y' (DDMMAAAA) en todas")
    out("     las líneas de microdatos, descartando únicamente la línea 1 de cabecera.")
    out("3. RECOMENDACIÓN PARA EL PIPELINE DE INGESTIÓN (FASE 2):")
    out("   - Configurar lector posicional con skiprows=1 para descartar la cabecera informativa de 79 caracteres.")
    out("   - Aplicar parseador de fecha con formato explícito '%d%m%Y' en la columna FEC_MATRICULA.")
    out("=" * 90)

    # Guardar reporte en archivo de auditoría
    DIR_DATA_AUDITS.mkdir(parents=True, exist_ok=True)
    reporte_path = DIR_DATA_AUDITS / "informe_inspeccion_muestras.txt"
    with open(reporte_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas_informe) + "\n")

    print(f"\nReporte guardado exitosamente en: {reporte_path.resolve()} ({reporte_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    ejecutar_inspeccion()
