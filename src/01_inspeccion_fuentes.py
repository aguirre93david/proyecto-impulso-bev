
from pathlib import Path
from collections import Counter
from datetime import datetime
import importlib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")

RUTA = config_module.RUTA_ORIGEN_TXT
ENCODING_TXT = config_module.ENCODING_TXT

ARCHIVOS_A_INSPECCIONAR = [
    "export_mensual_mat_201501.txt",
    "export_mensual_mat_202501.txt",
    "export_mensual_mat_202604.txt",
    "export_mat_20260504.txt",
    "export_mat_20261106.txt",
]

def inspeccionar_archivo(nombre):
    ruta = RUTA / nombre

    if not ruta.exists():
        print(f"\nNO ENCONTRADO: {nombre}")
        return

    fechas = Counter()
    longitudes = Counter()
    registros = 0
    fechas_invalidas = 0

    with ruta.open("r", encoding=ENCODING_TXT) as archivo:
        for linea in archivo:
            linea = linea.rstrip("\r\n")

            if not linea.strip():
                continue

            registros += 1
            longitudes[len(linea)] += 1

            fecha = linea[:8].strip()

            try:
                fecha_dt = datetime.strptime(fecha, "%Y%m%d")
                fechas[fecha_dt.strftime("%Y-%m-%d")] += 1
            except ValueError:
                fechas_invalidas += 1

    print("\n" + "=" * 65)
    print(f"ARCHIVO: {nombre}")
    print(f"TAMAÑO: {ruta.stat().st_size / 1024 / 1024:.2f} MB")
    print(f"REGISTROS: {registros:,}")
    print(f"FECHAS DISTINTAS: {len(fechas)}")
    print(f"FECHAS NO INTERPRETADAS: {fechas_invalidas:,}")

    if fechas:
        print(f"FECHA MÍNIMA: {min(fechas)}")
        print(f"FECHA MÁXIMA: {max(fechas)}")

        print("\nREGISTROS POR FECHA:")
        for fecha, cantidad in sorted(fechas.items()):
            print(f"  {fecha}: {cantidad:,}")

    print("\nLONGITUDES DE REGISTRO MÁS FRECUENTES:")
    for longitud, cantidad in longitudes.most_common(5):
        print(f"  {longitud} caracteres: {cantidad:,}")


for nombre in ARCHIVOS_A_INSPECCIONAR:
    inspeccionar_archivo(nombre)

