"""
Módulo de Configuración Centralizada - Proyecto 'Impulso Coche Eléctrico España'
Fase 0: Configuración de Entorno, Parámetros y Validación de Rutas.
"""

from pathlib import Path
import sys
import yaml

# Garantizar salida UTF-8 en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 1. Resolución de Rutas Base del Proyecto
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 2. Rutas del Directorio Estándar del Proyecto
DIR_CONFIG = PROJECT_ROOT / "config"
DIR_DATA = PROJECT_ROOT / "data"
DIR_DATA_RAW = DIR_DATA / "raw"
DIR_DATA_INTERIM = DIR_DATA / "interim"
DIR_DATA_PROCESSED = DIR_DATA / "processed"
DIR_DATA_AUDITS = DIR_DATA / "audits"

DIR_OUTPUTS = PROJECT_ROOT / "outputs"
DIR_OUTPUTS_FIGURES = DIR_OUTPUTS / "figures"
DIR_OUTPUTS_TABLES = DIR_OUTPUTS / "tables"
DIR_OUTPUTS_LINKEDIN = DIR_OUTPUTS / "linkedin"
DIR_OUTPUTS_REPORTS = DIR_OUTPUTS / "reports"

DIR_TESTS = PROJECT_ROOT / "tests"
DIR_DOCUMENTACION = PROJECT_ROOT / "documentacion"

REQUIRED_DIRECTORIES = [
    DIR_CONFIG,
    DIR_DATA_RAW,
    DIR_DATA_INTERIM,
    DIR_DATA_PROCESSED,
    DIR_DATA_AUDITS,
    DIR_OUTPUTS_FIGURES,
    DIR_OUTPUTS_TABLES,
    DIR_OUTPUTS_LINKEDIN,
    DIR_OUTPUTS_REPORTS,
    DIR_TESTS,
    DIR_DOCUMENTACION,
]


def ensure_directories():
    """Crea automáticamente las carpetas estándar y de salida si no existen."""
    for directory in REQUIRED_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    """
    Carga la configuración desde config/config.local.yaml.
    Si no existe, emite advertencia e intenta cargar config/config.example.yaml.
    Valida la existencia de la ruta origen de datos en solo lectura.
    """
    config_local = DIR_CONFIG / "config.local.yaml"
    config_example = DIR_CONFIG / "config.example.yaml"

    if config_local.exists():
        config_path = config_local
    elif config_example.exists():
        print(f"[ADVERTENCIA] No se encontró {config_local.name}. Usando {config_example.name}.")
        config_path = config_example
    else:
        raise FileNotFoundError(
            f"No se encontró archivo de configuración en {DIR_CONFIG}. "
            "Debe existir config.local.yaml o config.example.yaml."
        )

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Validar campos obligatorios
    campos_requeridos = ["ruta_origen_txt", "encoding_txt", "fecha_inicio", "fecha_corte"]
    for campo in campos_requeridos:
        if campo not in config:
            raise KeyError(f"El archivo de configuración {config_path} no define '{campo}'.")

    # Validar existencia de la ruta origen (solo lectura estricta)
    ruta_origen = Path(config["ruta_origen_txt"])
    if not ruta_origen.exists():
        raise FileNotFoundError(
            f"ERROR CRÍTICO: La ruta origen de datos especificada no existe:\n  -> {ruta_origen.resolve()}\n"
            "Verifique la ruta configurada en config/config.local.yaml."
        )

    config["ruta_origen_path"] = ruta_origen
    config["config_file_loaded"] = str(config_path)

    return config


# Ejecución al importar el módulo para inicializar entorno
ensure_directories()
CONFIG = load_config()

# Exportación de constantes de acceso directo
RUTA_ORIGEN_TXT = CONFIG["ruta_origen_path"]
ENCODING_TXT = CONFIG["encoding_txt"]
FECHA_INICIO = CONFIG["fecha_inicio"]
FECHA_CORTE = CONFIG["fecha_corte"]


if __name__ == "__main__":
    print("=" * 80)
    print("PROYECTO: IMPULSO COCHE ELÉCTRICO ESPAÑA - CONFIGURACIÓN DEL SISTEMA (FASE 0)")
    print("=" * 80)
    print(f"Raíz del proyecto      : {PROJECT_ROOT}")
    print(f"Archivo de config      : {CONFIG['config_file_loaded']}")
    print(f"Ruta origen TXT (DGT)  : {RUTA_ORIGEN_TXT}")
    print(f"Ruta origen existe     : {'[OK] SÍ' if RUTA_ORIGEN_TXT.exists() else '[ERROR] NO'}")
    print(f"Codificación TXT       : {ENCODING_TXT}")
    print(f"Rango de fechas config : {FECHA_INICIO} a {FECHA_CORTE}")
    print("-" * 80)
    print("Directorios del proyecto verificados / creados:")
    for d in REQUIRED_DIRECTORIES:
        rel_path = d.relative_to(PROJECT_ROOT)
        print(f"  [OK] ./{rel_path}")
    print("=" * 80)
    print("Configuración validada correctamente y entorno listo.")
