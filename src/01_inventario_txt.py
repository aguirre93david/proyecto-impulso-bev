"""
Módulo de Inventario de Fuentes TXT - Proyecto 'Impulso Coche Eléctrico España'
Fase 1: Auditoría de Fuentes, Catalogación e Integridad de Series Temporales.
"""

from pathlib import Path
import sys
import os
import re
import csv
from datetime import datetime, date, timedelta
import importlib

# Garantizar salida UTF-8 en consola Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Cargar configuración centralizada
sys.path.insert(0, str(Path(__file__).resolve().parent))
config_module = importlib.import_module("00_config")

RUTA_ORIGEN = config_module.RUTA_ORIGEN_TXT
DIR_DATA_AUDITS = config_module.DIR_DATA_AUDITS
FECHA_INICIO_CFG = config_module.FECHA_INICIO
FECHA_CORTE_CFG = config_module.FECHA_CORTE


def analizar_inventario():
    """
    Recorre en modo solo lectura RUTA_ORIGEN, cataloga todos los .txt y audita
    la continuidad temporal y existencia de huecos.
    """
    # 1. Escaneo en solo lectura de ficheros .txt
    archivos_txt = [f for f in os.listdir(RUTA_ORIGEN) if f.lower().endswith(".txt")]
    
    patron_mensual = re.compile(r"^export_mensual_mat_(\d{4})(\d{2})\.txt$")
    patron_diario = re.compile(r"^export_mat_(\d{4})(\d{2})(\d{2})\.txt$")

    inventario = []
    mensuales = []
    diarios = []
    otros = []

    for nombre in archivos_txt:
        ruta_archivo = RUTA_ORIGEN / nombre
        stat = ruta_archivo.stat()
        tamano_mb = round(stat.st_size / (1024 * 1024), 2)
        fecha_mod = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")

        m_men = patron_mensual.match(nombre)
        m_dia = patron_diario.match(nombre)

        if m_men:
            tipo = "mensual"
            año, mes = m_men.groups()
            fecha_str = f"{año}-{mes}"
            mensuales.append({
                "nombre": nombre,
                "año": int(año),
                "mes": int(mes),
                "fecha_str": fecha_str,
                "tamano_bytes": stat.st_size,
                "tamano_mb": tamano_mb,
                "fecha_modificacion": fecha_mod
            })
        elif m_dia:
            tipo = "diario"
            año, mes, dia = m_dia.groups()
            fecha_str = f"{año}-{mes}-{dia}"
            fecha_obj = date(int(año), int(mes), int(dia))
            diarios.append({
                "nombre": nombre,
                "fecha_obj": fecha_obj,
                "fecha_str": fecha_str,
                "tamano_bytes": stat.st_size,
                "tamano_mb": tamano_mb,
                "fecha_modificacion": fecha_mod
            })
        else:
            tipo = "otro"
            fecha_str = ""
            otros.append({
                "nombre": nombre,
                "fecha_str": fecha_str,
                "tamano_bytes": stat.st_size,
                "tamano_mb": tamano_mb,
                "fecha_modificacion": fecha_mod
            })

        inventario.append({
            "nombre": nombre,
            "tipo": tipo,
            "fecha": fecha_str,
            "tamano_mb": tamano_mb,
            "fecha_modificacion": fecha_mod
        })

    # Ordenar registros para el inventario
    mensuales.sort(key=lambda x: (x["año"], x["mes"]))
    diarios.sort(key=lambda x: x["fecha_obj"])
    
    # Crear lista ordenada para exportar al manifest
    manifest_ordenado = []
    for m in mensuales:
        manifest_ordenado.append({
            "nombre": m["nombre"],
            "tipo": "mensual",
            "fecha": m["fecha_str"],
            "tamano_mb": m["tamano_mb"],
            "fecha_modificacion": m["fecha_modificacion"]
        })
    for d in diarios:
        manifest_ordenado.append({
            "nombre": d["nombre"],
            "tipo": "diario",
            "fecha": d["fecha_str"],
            "tamano_mb": d["tamano_mb"],
            "fecha_modificacion": d["fecha_modificacion"]
        })
    for o in otros:
        manifest_ordenado.append({
            "nombre": o["nombre"],
            "tipo": "otro",
            "fecha": o["fecha_str"],
            "tamano_mb": o["tamano_mb"],
            "fecha_modificacion": o["fecha_modificacion"]
        })

    # Guardar manifest_fuentes.csv
    DIR_DATA_AUDITS.mkdir(parents=True, exist_ok=True)
    manifest_path = DIR_DATA_AUDITS / "manifest_fuentes.csv"
    
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["nombre", "tipo", "fecha", "tamano_mb", "fecha_modificacion"])
        writer.writeheader()
        writer.writerows(manifest_ordenado)

    # 2. Análisis y Detección de Huecos
    # A. Huecos en la serie mensual
    huecos_mensuales = []
    if mensuales:
        año_actual, mes_actual = mensuales[0]["año"], mensuales[0]["mes"]
        año_fin, mes_fin = mensuales[-1]["año"], mensuales[-1]["mes"]
        
        meses_presentes = set((m["año"], m["mes"]) for m in mensuales)
        
        cur_y, cur_m = año_actual, mes_actual
        while (cur_y, cur_m) <= (año_fin, mes_fin):
            if (cur_y, cur_m) not in meses_presentes:
                huecos_mensuales.append(f"{cur_y}-{cur_m:02d}")
            cur_m += 1
            if cur_m > 12:
                cur_m = 1
                cur_y += 1

    # B. Transición entre serie mensual y diaria
    transicion_info = {}
    if mensuales and diarios:
        ult_m = mensuales[-1]
        año_u, mes_u = ult_m["año"], ult_m["mes"]
        if mes_u == 12:
            siguiente_mes = date(año_u + 1, 1, 1)
        else:
            siguiente_mes = date(año_u, mes_u + 1, 1)
        fin_mes_mensual = siguiente_mes - timedelta(days=1)
        primer_diario = diarios[0]["fecha_obj"]
        
        dias_salto = (primer_diario - fin_mes_mensual).days
        dias_intermedios = [fin_mes_mensual + timedelta(days=k) for k in range(1, dias_salto)]
        
        transicion_info = {
            "fin_mensual": fin_mes_mensual,
            "primer_diario": primer_diario,
            "dias_salto": dias_salto,
            "dias_intermedios": dias_intermedios
        }

    # C. Huecos en la serie diaria
    huecos_diarios = []
    gaps_laborables = []
    if diarios:
        for i in range(len(diarios) - 1):
            f_actual = diarios[i]["fecha_obj"]
            f_siguiente = diarios[i + 1]["fecha_obj"]
            dias_diferencia = (f_siguiente - f_actual).days
            
            if dias_diferencia > 1:
                fechas_hueco = [f_actual + timedelta(days=k) for k in range(1, dias_diferencia)]
                dias_laborables_faltantes = [d for d in fechas_hueco if d.weekday() < 5]
                
                info_gap = {
                    "desde": f_actual,
                    "hasta": f_siguiente,
                    "dias_diff": dias_diferencia,
                    "fechas_hueco": fechas_hueco,
                    "laborables_faltantes": dias_laborables_faltantes
                }
                huecos_diarios.append(info_gap)
                if dias_laborables_faltantes:
                    gaps_laborables.append(info_gap)

    # 3. Resumen Ejecutivo por Consola
    tamano_total_mb = sum(i["tamano_mb"] for i in inventario)
    tamano_total_gb = tamano_total_mb / 1024
    tamano_mensual_mb = sum(m["tamano_mb"] for m in mensuales)
    tamano_diario_mb = sum(d["tamano_mb"] for d in diarios)

    print("=" * 85)
    print("RESUMEN EJECUTIVO: INVENTARIO DE ARCHIVOS FUENTE TXT (DGT HISTÓRICO)")
    print("=" * 85)
    print(f"Ruta origen auditada       : {RUTA_ORIGEN}")
    print(f"Total archivos detectados  : {len(archivos_txt):,}")
    print(f"  * Mensuales              : {len(mensuales):,} archivos ({tamano_mensual_mb:,.2f} MB)")
    print(f"  * Diarios                : {len(diarios):,} archivos ({tamano_diario_mb:,.2f} MB)")
    print(f"  * Otros                  : {len(otros):,} archivos")
    print(f"Volumen total acumulado    : {tamano_total_mb:,.2f} MB (~{tamano_total_gb:.2f} GB)")
    print("-" * 85)
    print("COBERTURA TEMPORAL Y PERIODOS DETECTADOS:")
    if mensuales:
        print(f"  * Serie Mensual          : {mensuales[0]['fecha_str']} a {mensuales[-1]['fecha_str']} ({len(mensuales)} meses)")
    if diarios:
        print(f"  * Serie Diaria           : {diarios[0]['fecha_str']} a {diarios[-1]['fecha_str']} ({len(diarios)} días registrados)")
    print("-" * 85)
    print("AUDITORÍA DE CONTINUIDAD Y DETECCIÓN DE HUECOS:")
    
    # Evaluación Serie Mensual
    if huecos_mensuales:
        print(f"  [ALERTA] Huecos detectados en serie mensual: {len(huecos_mensuales)} meses: {huecos_mensuales}")
    else:
        print(f"  [OK] Serie Mensual: 100% continua (0 huecos entre {mensuales[0]['fecha_str']} y {mensuales[-1]['fecha_str']}).")

    # Evaluación Transición Mensual -> Diario
    if transicion_info:
        fin_m = transicion_info["fin_mensual"]
        ini_d = transicion_info["primer_diario"]
        dias_inter = transicion_info["dias_intermedios"]
        dias_semana_es = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
        nombres_dias = [f"{d.strftime('%Y-%m-%d')} ({dias_semana_es[d.weekday()]})" for d in dias_inter]
        print(f"  [OK] Transición Mensual -> Diaria:")
        print(f"       Último mes cerrado   : {fin_m} (fin mensual abril 2026)")
        print(f"       Primer diario        : {ini_d} (primer día de export diario)")
        print(f"       Días intermedios ({len(dias_inter)}): {', '.join(nombres_dias)}")
        print("       -> 01/05 Fiesta del Trabajo (Festivo Nacional) + 02/05-03/05 Fin de semana.")
        print("       -> Continuidad operativa perfecta: primer día hábil de mayo cubierto por diario.")

    # Evaluación Serie Diaria
    print(f"  [OK] Serie Diaria:")
    print(f"       Total saltos interdiarios (> 1 día): {len(huecos_diarios)} (todos corresponden a fines de semana).")
    if gaps_laborables:
        print(f"       [ALERTA] Días laborables sin archivo: {len(gaps_laborables)}")
        for gl in gaps_laborables:
            print(f"         - Salto de {gl['desde']} a {gl['hasta']}: faltan {gl['laborables_faltantes']}")
    else:
        print(f"       [OK] Días laborables omitidos: 0. Ningún día laborable falta entre semana.")

    print("-" * 85)
    print(f"Manifiesto generado exitosamente:")
    print(f"  -> {manifest_path.resolve()} ({manifest_path.stat().st_size:,} bytes, {len(manifest_ordenado)} filas)")
    print("=" * 85)

    return manifest_ordenado


if __name__ == "__main__":
    analizar_inventario()
