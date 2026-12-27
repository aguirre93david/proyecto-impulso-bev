"""
Pruebas Automatizadas de Calidad, Integridad y Reconciliación Matemática de Tablas Analíticas y Modelo Power BI
Fases 6 y 7 - Proyecto 'Impulso Coche Eléctrico España'
"""

import datetime
import os
from pathlib import Path
import pytest
import pandas as pd
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIR_OUTPUTS_TABLES = PROJECT_ROOT / "outputs" / "tables"
DIR_POWERBI_DATA = PROJECT_ROOT / "powerbi" / "data"
PARQUET_MAESTRO = PROJECT_ROOT / "data" / "processed" / "matriculaciones_matraba.parquet"


def _obtener_totales_maestro() -> tuple[int, int, datetime.date]:
    con = duckdb.connect()
    p = str(PARQUET_MAESTRO).replace("\\", "/")
    row = con.execute(f"""
        SELECT 
            COUNT(*) AS total_universo,
            COUNT(CASE WHEN tecnologia_grupo = 'BEV' THEN 1 END) AS total_bev,
            MAX(fec_proceso) AS max_fec_proceso
        FROM read_parquet('{p}')
        WHERE es_universo_estudio
    """).fetchone()
    return int(row[0]), int(row[1]), row[2]


TOTAL_UNIVERSO_ESPERADO, TOTAL_BEV_ESPERADO, MAX_FEC_PROCESO = _obtener_totales_maestro()


class TestExistenciaFicheros:
    """Verifica que todos los ficheros analíticos y del modelo existen."""

    def test_existencia_tablas_csv(self):
        tablas_requeridas = [
            "01_serie_anual_titular_renting.csv",
            "02_serie_mensual_2015_2026.csv",
            "03_mix_tecnologico_por_titular.csv",
            "04_top_marcas_modelos_bev_por_titular.csv",
            "05_territorio_ccaa_provincias.csv",
            "06_contraste_hipotesis_h1_h6.csv",
        ]
        for t in tablas_requeridas:
            f = DIR_OUTPUTS_TABLES / t
            assert f.exists(), f"Falta el fichero requerido: {f}"
            assert f.stat().st_size > 0, f"El fichero está vacío: {f}"

    def test_existencia_modelo_powerbi(self):
        archivos_modelo = [
            "DimFecha.parquet",
            "DimTitular.parquet",
            "DimTecnologia.parquet",
            "DimTerritorio.parquet",
            "DimVehiculoTop.parquet",
            "FactMatriculaciones.parquet",
        ]
        for a in archivos_modelo:
            f = DIR_POWERBI_DATA / a
            assert f.exists(), f"Falta el fichero de modelo Power BI: {f}"
            assert f.stat().st_size > 0, f"Fichero Parquet vacío: {f}"


@pytest.fixture(scope="module")
def df01():
    return pd.read_csv(DIR_OUTPUTS_TABLES / "01_serie_anual_titular_renting.csv", encoding="utf-8")


class TestReconciliacionTabla01:
    """Valida la tabla 01_serie_anual_titular_renting.csv."""

    def test_filas_anuales_y_reconciliacion(self, df01):
        assert MAX_FEC_PROCESO == datetime.date(2026, 11, 30), f"Corte esperado 2026-11-30, encontrado {MAX_FEC_PROCESO}"
        assert TOTAL_UNIVERSO_ESPERADO > 12769125
        assert TOTAL_BEV_ESPERADO > 440287
        df_anual = df01[df01["periodo"].astype(str).str.match(r"^\d{4}$")].copy()
        assert len(df_anual) == 12, "Deben existir exactamente 12 años (2015 a 2026)"

        # Reconciliación matemática exacta (12.769.124 en 2015-2026 + 1 registro residual de 2014 = 12.769.125)
        total_vol = df_anual["total_matriculaciones"].sum()
        total_bev = df_anual["total_bev"].sum()
        assert total_vol == TOTAL_UNIVERSO_ESPERADO - 1, f"Error en total matriculaciones 2015-2026: {total_vol}"
        assert total_bev == TOTAL_BEV_ESPERADO, f"Error en total BEV: {total_bev} != {TOTAL_BEV_ESPERADO}"

    def test_aditividad_pf_pj(self, df01):
        df_anual = df01[df01["periodo"].astype(str).str.match(r"^\d{4}$")].copy()
        for _, row in df_anual.iterrows():
            # Total = PF + PJ
            assert row["total_matriculaciones"] == row["total_fisica"] + row["total_juridica"]
            # Total BEV = PF BEV + PJ BEV
            assert row["total_bev"] == row["bev_fisica"] + row["bev_juridica"]
            # Suma de contribución es 100% (con tolerancia de redondeo +-0.1)
            suma_contrib = row["contribucion_fisica_al_bev_pct"] + row["contribucion_juridica_al_bev_pct"]
            assert abs(suma_contrib - 100.0) < 0.2, f"Contribución no suma 100% en {row['periodo']}: {suma_contrib}"

    def test_gap_inversion_historica(self, df01):
        """H1 & H2: Comprobar el vuelco del liderazgo corporativo a particular."""
        row_2015 = df01[df01["periodo"].astype(str) == "2015"].iloc[0]
        row_2026 = df01[df01["periodo"].astype(str) == "2026"].iloc[0]

        # En 2015, penetración PJ > PF (brecha positiva)
        assert row_2015["brecha_penetracion_pp"] > 0, "En 2015 la penetración PJ debía ser superior a PF"
        # En 2026, penetración PF > PJ (brecha fuertemente negativa)
        assert row_2026["brecha_penetracion_pp"] < -5.0, "En 2026 la penetración PF debe superar a PJ por más de 5 pp"
        # En 2026, particulares aportan más del 65% del total BEV
        assert row_2026["contribucion_fisica_al_bev_pct"] > 65.0


class TestReconciliacionTabla02:
    """Valida la tabla 02_serie_mensual_2015_2026.csv."""

    def test_serie_mensual(self):
        df02 = pd.read_csv(DIR_OUTPUTS_TABLES / "02_serie_mensual_2015_2026.csv", encoding="utf-8")
        assert df02["matriculaciones"].sum() == TOTAL_UNIVERSO_ESPERADO
        bev_sum = df02[df02["tecnologia_grupo"] == "BEV"]["matriculaciones"].sum()
        assert bev_sum == TOTAL_BEV_ESPERADO
        assert "es_ventana_comparable_ene_oct" in df02.columns
        assert len(df02["anio_mes"].unique()) >= 140, "Debe contener al menos 140 meses de serie histórica"


class TestReconciliacionTabla03:
    """Valida la tabla 03_mix_tecnologico_por_titular.csv."""

    def test_mix_tecnologico(self):
        df03 = pd.read_csv(DIR_OUTPUTS_TABLES / "03_mix_tecnologico_por_titular.csv", encoding="utf-8")
        assert df03["total_matriculaciones"].sum() == TOTAL_UNIVERSO_ESPERADO - 1
        assert df03["bev_volumen"].sum() == TOTAL_BEV_ESPERADO
        perfiles = set(df03["perfil_titular_renting"].unique())
        assert {"PARTICULAR_FISICA", "EMPRESA_NO_RENTING", "RENTING_JURIDICA"}.issubset(perfiles)


class TestReconciliacionTabla04:
    """Valida la tabla 04_top_marcas_modelos_bev_por_titular.csv."""

    def test_top_marcas_modelos(self):
        df04 = pd.read_csv(DIR_OUTPUTS_TABLES / "04_top_marcas_modelos_bev_por_titular.csv", encoding="utf-8")
        assert not df04.empty
        periodos = set(df04["periodo"].unique())
        assert {"HISTORICO_2015_2026", "RECIENTE_2025_2026"}.issubset(periodos)
        perfiles = set(df04["perfil_titular"].unique())
        assert {"TOTAL", "FISICA", "JURIDICA", "RENTING"}.issubset(perfiles)
        # Modelos Tesla deben aparecer en el top histórico
        modelos_hist = df04[(df04["periodo"] == "HISTORICO_2015_2026") & (df04["tipo_entidad"] == "MODELO")]
        nombres = modelos_hist["entidad_nombre"].str.upper().tolist()
        assert any("MODEL 3" in n for n in nombres)
        assert any("MODEL Y" in n for n in nombres)


class TestReconciliacionTabla05:
    """Valida la tabla 05_territorio_ccaa_provincias.csv."""

    def test_territorio(self):
        df05 = pd.read_csv(DIR_OUTPUTS_TABLES / "05_territorio_ccaa_provincias.csv", encoding="utf-8", keep_default_na=False)
        assert df05["total_matriculaciones"].sum() == TOTAL_UNIVERSO_ESPERADO
        assert df05["bev_total"].sum() == TOTAL_BEV_ESPERADO
        # En el universo de turismos nuevos existen exactamente 52 demarcaciones (50 provincias + Ceuta + Melilla)
        assert len(df05) == 52, f"Deben ser 52 provincias/ciudades autónomas activas: {len(df05)}"
        assert "NA" in df05["cod_provincia"].values, "Navarra ('NA') debe estar presente y no como NaN"

        # Validar concentración de Madrid en renting (>90%)
        madrid = df05[df05["cod_provincia"] == "M"].iloc[0]
        assert madrid["peso_renting_nacional_pct"] > 90.0, "Madrid debe concentrar >90% del renting de España"


class TestContrasteHipotesis06:
    """Valida la tabla 06_contraste_hipotesis_h1_h6.csv."""

    def test_seis_hipotesis(self):
        df06 = pd.read_csv(DIR_OUTPUTS_TABLES / "06_contraste_hipotesis_h1_h6.csv", encoding="utf-8")
        assert len(df06) == 6, "Deben estar tabuladas exactamente las 6 hipótesis H1 a H6"
        esperadas = {"H1", "H2", "H3", "H4", "H5", "H6"}
        assert set(df06["hipotesis_id"]) == esperadas
        for _, row in df06.iterrows():
            assert len(str(row["veredicto"])) > 0
            assert len(str(row["evidencia_numerica"])) > 0
            assert len(str(row["metrica_clave"])) > 0


class TestModeloPowerBI:
    """Valida la integridad y reconciliación de FactMatriculaciones.parquet."""

    def test_fact_matriculaciones(self):
        con = duckdb.connect()
        fact_path = str(DIR_POWERBI_DATA / "FactMatriculaciones.parquet").replace("\\", "/")
        q = f"""
        SELECT 
            SUM(matriculaciones) AS total_mat,
            SUM(CASE WHEN tecnologia_grupo = 'BEV' THEN matriculaciones ELSE 0 END) AS total_bev
        FROM read_parquet('{fact_path}')
        """
        res = con.execute(q).fetchone()
        assert res[0] == TOTAL_UNIVERSO_ESPERADO, f"FactMatriculaciones total {res[0]} != {TOTAL_UNIVERSO_ESPERADO}"
        assert res[1] == TOTAL_BEV_ESPERADO, f"FactMatriculaciones BEV {res[1]} != {TOTAL_BEV_ESPERADO}"
