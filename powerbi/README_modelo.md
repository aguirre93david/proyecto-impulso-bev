# Guía de Conexión, Arquitectura en Estrella y Diseño de Reportes — Power BI Desktop
## Proyecto: Impulso Coche Eléctrico España (2015–2026)

Este documento detalla paso a paso cómo conectar **Power BI Desktop** a los ficheros Parquet optimizados generados en `powerbi/data/`, cómo configurar las relaciones del **Modelo en Estrella (Star Schema)**, cómo marcar la tabla de calendario y cómo estructurar las páginas del informe ejecutivo.

---

### 1. Ubicación y Estructura de Ficheros de Datos

Todos los ficheros han sido preprocesados con compresión Zstandard (`zstd`), optimizados para un rendimiento instantáneo en el motor **VertiPaq** de Power BI Desktop (tamaño total < 45 MB):

| Fichero | Tipo | Registros | Clave Primaria / Relacional | Descripción |
| :--- | :---: | :---: | :---: | :--- |
| `powerbi/data/FactMatriculaciones.parquet` | **Hechos** | ~6.082.393 | N/A (FK a dimensiones) | Grano transaccional analítico por fecha, provincia, titular, renting, tecnología y vehículo. |
| `powerbi/data/DimFecha.parquet` | **Dimensión** | 3.006 | `Fecha` (Date) | Dimensión temporal continua desde 2015-01-02 hasta corte 2026. Incluye bandera `EsVentanaComparableEneOct`. |
| `powerbi/data/DimTitular.parquet` | **Dimensión** | 4 | Clave compuesta `titular_tipo` + `es_renting` | Segmentación particular vs. empresa y compra directa vs. renting. |
| `powerbi/data/DimTecnologia.parquet` | **Dimensión** | 9 | `tecnologia_grupo` | Catálogo de tecnologías (BEV, PHEV, HEV, Gasolina, Diésel...) con etiqueta ambiental DGT. |
| `powerbi/data/DimTerritorio.parquet` | **Dimensión** | 54 | `cod_provincia` | Provincias oficiales de la DGT, Comunidades Autónomas y banderas de fiscalidad/insularidad. |
| `powerbi/data/DimVehiculoTop.parquet` | **Dimensión** | 19.719 | `marca_canonica` + `modelo_canonico` | Catálogo depurado de marcas y modelos canónicos con flags de Top BEV. |

---

### 2. Guía de Carga e Importación en Power BI Desktop

1. Abre **Power BI Desktop**.
2. En la cinta de opciones, selecciona **Obtener datos** -> **Más...** -> busca **Parquet** -> pulsa **Conectar**.
3. Selecciona la ruta absoluta o relativa de cada fichero Parquet ubicado en la carpeta `powerbi/data/`:
   - `DimFecha.parquet`
   - `DimTitular.parquet`
   - `DimTecnologia.parquet`
   - `DimTerritorio.parquet`
   - `DimVehiculoTop.parquet`
   - `FactMatriculaciones.parquet`
4. Pulsa **Cargar** (modo de almacenamiento: **Importar**).

---

### 3. Configuración del Diagrama del Modelo (Star Schema)

En la vista de **Modelo** (Model View), establece las siguientes relaciones unidireccionales (1 a Muchos, `1:*`, con filtro cruzado sencillo de Dimensión hacia Hechos):

```mermaid
classDiagram
    direction TB
    DimFecha "1" --> "*" FactMatriculaciones : Fecha (1:N)
    DimTitular "1" --> "*" FactMatriculaciones : titular_tipo + es_renting (1:N)
    DimTecnologia "1" --> "*" FactMatriculaciones : tecnologia_grupo (1:N)
    DimTerritorio "1" --> "*" FactMatriculaciones : cod_provincia (1:N)
    DimVehiculoTop "1" --> "*" FactMatriculaciones : marca_canonica (1:N)

    class FactMatriculaciones {
        Fecha : DATE
        cod_provincia : VARCHAR
        titular_tipo : VARCHAR
        es_renting : VARCHAR
        tecnologia_grupo : VARCHAR
        marca_canonica : VARCHAR
        modelo_canonico : VARCHAR
        matriculaciones : INT
        autonomia_electrica_km_suma : INT
        matriculaciones_con_autonomia : INT
        kw_itv_suma : FLOAT
        matriculaciones_con_kw : INT
        consumo_wh_km_suma : INT
        matriculaciones_con_consumo : INT
    }

    class DimFecha {
        Fecha : DATE [PK]
        Anio : INT
        Mes : INT
        MesNombre : VARCHAR
        AnioMes : VARCHAR
        Trimestre : INT
        TrimestreNombre : VARCHAR
        AnioTrimestre : VARCHAR
        EsVentanaComparableEneOct : BOOLEAN
    }

    class DimTitular {
        titular_tipo : VARCHAR
        es_renting : VARCHAR
        CanalTitular : VARCHAR
        EsPersonaFisica : BOOLEAN
        EsRenting : BOOLEAN
    }

    class DimTecnologia {
        tecnologia_grupo : VARCHAR [PK]
        NombreTecnologia : VARCHAR
        TipoElectrificacion : VARCHAR
        EsBEV : BOOLEAN
        EsElectrificado : BOOLEAN
        EtiquetaDGT : VARCHAR
    }

    class DimTerritorio {
        cod_provincia : VARCHAR [PK]
        provincia_nombre : VARCHAR
        ccaa_nombre : VARCHAR
        EsMadrid : BOOLEAN
        EsCanarias : BOOLEAN
        EsBaleares : BOOLEAN
    }

    class DimVehiculoTop {
        marca_canonica : VARCHAR
        modelo_canonico : VARCHAR
        EsMarcaTopBEV : BOOLEAN
        EsModeloTopBEV : BOOLEAN
    }
```

#### Detalle de Claves Relacionales:
1. **DimFecha[Fecha]** `(1)` ---> **FactMatriculaciones[Fecha]** `(*)`
2. **DimTecnologia[tecnologia_grupo]** `(1)` ---> **FactMatriculaciones[tecnologia_grupo]** `(*)`
3. **DimTerritorio[cod_provincia]** `(1)` ---> **FactMatriculaciones[cod_provincia]** `(*)`
4. **DimTitular**: Para relacionar con `FactMatriculaciones`, se puede crear una clave sintética en Power Query:  
   `[titular_tipo] & "-" & [es_renting]` en ambas tablas, o filtrar directamente por las columnas nativas.
5. **DimVehiculoTop**: Relación activa entre **DimVehiculoTop[marca_canonica]** `(1)` ---> **FactMatriculaciones[marca_canonica]** `(*)` (o clave compuesta concatenada `[marca_canonica] & "-" & [modelo_canonico]`).

---

### 4. Configuración de la Tabla de Fechas (Time Intelligence)

1. En el panel de campos, haz clic derecho sobre la tabla **DimFecha**.
2. Selecciona **Marcar como tabla de fechas** (Mark as Date Table).
3. En la columna de fecha única, selecciona **Fecha**.
4. Ordena la columna `MesNombre` por la columna numérica `Mes`.
5. Ordena la columna `TrimestreNombre` por la columna numérica `Trimestre`.
6. Ordena la columna `AnioMes` por `Fecha`.

---

### 5. Guía de Diseño de Pestañas del Reporte (Executive Dashboard)

Se recomienda una estructura en 5 páginas orientada a responder a las hipótesis estratégicas del proyecto:

#### Página 1: Visión General del Mercado y Mix Tecnológico (H1 & H4)
- **KPI Cards superiores:**
  - `[Total Matriculaciones]` (con filtro de año)
  - `[Matriculaciones BEV]`
  - `[Penetración BEV %]`
  - `[Penetración CERO (BEV+PHEV) %]`
  - `[Crecimiento YoY BEV %]` (usando ventana comparable Ene–Oct)
- **Gráfico de Área / Columnas Apiladas 100%:** Evolución anual del mix tecnológico (Gasolina, Diésel, HEV, PHEV, BEV) desde 2015 a 2026. Muestra el colapso del diésel y la escalada progresiva de HEV y BEV.
- **Gráfico de Líneas Temporal:** Serie mensual de penetración BEV (%) comparando particulares vs empresas.

#### Página 2: Particular vs Empresa: El Vuelco del Comprador (H1 & H2)
- **Gráfico de Líneas Dual:**
  - Eje X: `DimFecha[Anio]` (2015 a 2026).
  - Serie 1: `[Penetración BEV Particulares (PF) %]`.
  - Serie 2: `[Penetración BEV Empresas (PJ) %]`.
  - Destacar visualmente el punto de inflexión donde particulares superaron a empresas.
- **Gráfico de Barras / Columnas:** `[Gap Penetración PJ vs PF (pp)]` a lo largo de los años (+0,20 pp en 2015 -> -9,77 pp en 2026).
- **Gráfico de Donut / 100% Stacked Bar:** `[Contribución PF al Total BEV %]` vs `[Contribución PJ al Total BEV %]` demostrando que los particulares generan más del 68% de las compras de eléctricos en 2026.

#### Página 3: La Paradoja del Renting (H3)
- **Tarjeta Comparativa:**
  - `[Cuota Renting en Total Mercado %]` (~20%).
  - `[Contribución Renting al Total BEV %]` (~10% a 15%).
- **Matriz Analítica:**
  - Filas: `CanalTitular` (Particular, Empresa Compra Directa, Renting).
  - Columnas: `DimFecha[Anio]`.
  - Valores: `[Total Matriculaciones]`, `[Matriculaciones BEV]`, `[Penetración BEV %]`.
- **Interpretación Clave:** Evidencia empírica de la falta de tracción del renting en la electrificación pura debido a la incertidumbre sobre valores residuales a 48 meses.

#### Página 4: Top Modelos, Marcas y Especificaciones Técnicas (H5)
- **Top 10 Marcas BEV:** Gráfico de barras horizontales con `[Matriculaciones BEV]`.
- **Top 15 Modelos BEV:** Gráfico de barras clasificado por modelo (`Tesla Model 3`, `Tesla Model Y`, `Kia EV3`, `Renault Zoe`...).
- **Segmentador:** Particular (PF) vs Empresa (PJ) vs Renting para evidenciar qué modelos dominan cada segmento.
- **KPIs Técnicos:**
  - `[Autonomía Media Homologada BEV (km)]`
  - `[Potencia Media Homologada BEV (kW)]`
  - `[Consumo Medio Homologado BEV (Wh/km)]`

#### Página 5: Distribución Territorial y Distorsión Fiscal IVTM (H6)
- **Mapa de España / Coropletas:** Penetración BEV (%) por Comunidad Autónoma y Provincia.
- **Gráfico de Dispersión / Treemap:** Concentración de matriculaciones en la Comunidad de Madrid (>37% del total nacional y >92% del renting nacional).
- **Tabla de Alerta Fiscal (Paraísos Fiscales del IVTM):** Municipios de la Comunidad de Madrid (Robledo de Chavela, Moralzarzal, Las Rozas, Venturada, etc.) con penetración de empresas superior al 99% por baja tributación local de tracción mecánica.
