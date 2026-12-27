# Catálogo y Documentación de Medidas DAX — Power BI Desktop
## Proyecto: Impulso Coche Eléctrico España (2015–2026)

Este documento contiene la definición técnica exhaustiva, sintaxis DAX formateada, formato numérico recomendado y reglas de interpretación de negocio para todas las métricas analíticas del modelo semántico en estrella.

---

### Organización Recomendada en Power BI
Se recomienda crear una tabla vacía de soporte denominada `_Medidas` (o `Medidas`) para centralizar todas las métricas y agruparlas mediante **Display Folders** (Carpetas de visualización):
- `01. Métricas Base`
- `02. Ratios de Penetración`
- `03. Segmentación Titular y Renting`
- `04. Contribución al Mix BEV`
- `05. Comparabilidad Temporal (YoY)`
- `06. Indicadores Técnicos BEV`

---

### 1. Métricas Base de Volumen

#### `[Total Matriculaciones]`
Volumen total de turismos matriculados en el contexto de filtro actual (universo de estudio: turismos nuevos con titular PF/PJ identificado).
```dax
Total Matriculaciones = 
SUM(FactMatriculaciones[matriculaciones])
```
*Formato:* `#,##0`

#### `[Matriculaciones BEV]`
Volumen de turismos 100% eléctricos de batería (Battery Electric Vehicles).
```dax
Matriculaciones BEV = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[tecnologia_grupo] = "BEV"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones PHEV]`
Volumen de vehículos híbridos enchufables (Plug-in Hybrid Electric Vehicles).
```dax
Matriculaciones PHEV = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[tecnologia_grupo] = "PHEV"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones HEV]`
Volumen de vehículos híbridos convencionales no enchufables.
```dax
Matriculaciones HEV = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[tecnologia_grupo] = "HEV"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones Gasolina]`
Turismos matriculados con motor térmico de gasolina convencional.
```dax
Matriculaciones Gasolina = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[tecnologia_grupo] = "GASOLINA"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones Diésel]`
Turismos matriculados con motor térmico diésel convencional.
```dax
Matriculaciones Diésel = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[tecnologia_grupo] = "DIESEL"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones Cero Emisiones]`
Volumen de turismos con distintivo ambiental CERO de la DGT (BEV + PHEV + REEV + Pila de Hidrógeno).
```dax
Matriculaciones Cero Emisiones = 
CALCULATE(
    [Total Matriculaciones],
    DimTecnologia[EtiquetaDGT] = "CERO"
)
```
*Formato:* `#,##0`

---

### 2. Ratios de Penetración por Tecnología

> [!IMPORTANT]
> **Rigor Metodológico (AGENTS.md):**  
> La **Penetración BEV** mide la cuota de eléctricos dentro de las compras de un grupo específico:  
> `Penetración = BEV(Grupo) / Total(Grupo)`.  
> Nunca debe confundirse con la **Contribución**, que mide el peso de ese grupo sobre el total nacional de eléctricos: `Contribución = BEV(Grupo) / Total BEV`.

#### `[Penetración BEV %]`
Porcentaje de vehículos 100% eléctricos sobre el total de matriculaciones en el contexto filtrado.
```dax
Penetración BEV % = 
DIVIDE(
    [Matriculaciones BEV],
    [Total Matriculaciones],
    0
)
```
*Formato:* `0.00%`

#### `[Penetración PHEV %]`
Porcentaje de vehículos híbridos enchufables sobre el total de matriculaciones.
```dax
Penetración PHEV % = 
DIVIDE(
    [Matriculaciones PHEV],
    [Total Matriculaciones],
    0
)
```
*Formato:* `0.00%`

#### `[Penetración CERO (BEV+PHEV) %]`
Cuota total de mercado de vehículos con etiqueta CERO de la DGT.
```dax
Penetración CERO (BEV+PHEV) % = 
DIVIDE(
    [Matriculaciones Cero Emisiones],
    [Total Matriculaciones],
    0
)
```
*Formato:* `0.00%`

#### `[Penetración BEV Particulares (PF) %]`
Tasa de penetración del vehículo eléctrico dentro de las compras de particulares (personas físicas).
```dax
Penetración BEV Particulares (PF) % = 
CALCULATE(
    [Penetración BEV %],
    DimTitular[titular_tipo] = "FISICA"
)
```
*Formato:* `0.00%`

#### `[Penetración BEV Empresas (PJ) %]`
Tasa de penetración del vehículo eléctrico dentro de las compras corporativas (personas jurídicas).
```dax
Penetración BEV Empresas (PJ) % = 
CALCULATE(
    [Penetración BEV %],
    DimTitular[titular_tipo] = "JURIDICA"
)
```
*Formato:* `0.00%`

#### `[Penetración BEV Renting %]`
Tasa de penetración del vehículo eléctrico dentro de la flota matriculada bajo régimen de renting.
```dax
Penetración BEV Renting % = 
CALCULATE(
    [Penetración BEV %],
    DimTitular[es_renting] = "S"
)
```
*Formato:* `0.00%`

#### `[Gap Penetración PJ vs PF (pp)]`
Brecha en puntos porcentuales entre la tasa de adopción eléctrica en personas jurídicas y personas físicas. Un valor positivo indica liderazgo corporativo; un valor negativo confirma el vuelco histórico hacia el liderazgo del comprador particular.
```dax
Gap Penetración PJ vs PF (pp) = 
([Penetración BEV Empresas (PJ) %] - [Penetración BEV Particulares (PF) %]) * 100
```
*Formato:* `+0.00 pp;-0.00 pp;0.00 pp`

---

### 3. Segmentación de Mercado (Canal y Titular Registral)

#### `[Matriculaciones Particulares (PF)]`
```dax
Matriculaciones Particulares (PF) = 
CALCULATE(
    [Total Matriculaciones],
    DimTitular[titular_tipo] = "FISICA"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones Empresas (PJ)]`
```dax
Matriculaciones Empresas (PJ) = 
CALCULATE(
    [Total Matriculaciones],
    DimTitular[titular_tipo] = "JURIDICA"
)
```
*Formato:* `#,##0`

#### `[Matriculaciones Renting]`
```dax
Matriculaciones Renting = 
CALCULATE(
    [Total Matriculaciones],
    DimTitular[es_renting] = "S"
)
```
*Formato:* `#,##0`

#### `[Cuota Renting en Total Mercado %]`
Peso del canal renting sobre el volumen total de turismos nuevos.
```dax
Cuota Renting en Total Mercado % = 
DIVIDE(
    [Matriculaciones Renting],
    [Total Matriculaciones],
    0
)
```
*Formato:* `0.00%`

---

### 4. Contribución y Distribución del Total BEV

#### `[BEV Particulares (PF)]`
```dax
BEV Particulares (PF) = 
CALCULATE(
    [Matriculaciones BEV],
    DimTitular[titular_tipo] = "FISICA"
)
```
*Formato:* `#,##0`

#### `[BEV Empresas (PJ)]`
```dax
BEV Empresas (PJ) = 
CALCULATE(
    [Matriculaciones BEV],
    DimTitular[titular_tipo] = "JURIDICA"
)
```
*Formato:* `#,##0`

#### `[BEV Renting]`
```dax
BEV Renting = 
CALCULATE(
    [Matriculaciones BEV],
    DimTitular[es_renting] = "S"
)
```
*Formato:* `#,##0`

#### `[Contribución PF al Total BEV %]`
Porcentaje de los coches eléctricos que son propiedad de personas físicas respecto al total nacional de BEVs.
```dax
Contribución PF al Total BEV % = 
DIVIDE(
    [BEV Particulares (PF)],
    CALCULATE([Matriculaciones BEV], ALL(DimTitular)),
    0
)
```
*Formato:* `0.00%`

#### `[Contribución PJ al Total BEV %]`
Porcentaje de los coches eléctricos matriculados por empresas respecto al total nacional de BEVs.
```dax
Contribución PJ al Total BEV % = 
DIVIDE(
    [BEV Empresas (PJ)],
    CALCULATE([Matriculaciones BEV], ALL(DimTitular)),
    0
)
```
*Formato:* `0.00%`

#### `[Contribución Renting al Total BEV %]`
Porcentaje de los turismos eléctricos totales matriculados como vehículos de renting.
```dax
Contribución Renting al Total BEV % = 
DIVIDE(
    [BEV Renting],
    CALCULATE([Matriculaciones BEV], ALL(DimTitular)),
    0
)
```
*Formato:* `0.00%`

---

### 5. Comparabilidad Temporal y Variación Interanual (YoY)

> [!NOTE]
> Dado que el año 2026 contiene datos hasta el corte de noviembre, para realizar comparativas homogéneas sin estacionalidad ni sesgo temporal se utiliza la columna booleana `DimFecha[EsVentanaComparableEneOct]` (meses de enero a octubre inclusive).

#### `[Total Ventana Comparable Ene-Oct]`
```dax
Total Ventana Comparable Ene-Oct = 
CALCULATE(
    [Total Matriculaciones],
    DimFecha[EsVentanaComparableEneOct] = TRUE()
)
```
*Formato:* `#,##0`

#### `[BEV Ventana Comparable Ene-Oct]`
```dax
BEV Ventana Comparable Ene-Oct = 
CALCULATE(
    [Matriculaciones BEV],
    DimFecha[EsVentanaComparableEneOct] = TRUE()
)
```
*Formato:* `#,##0`

#### `[Penetración BEV Ventana Ene-Oct %]`
```dax
Penetración BEV Ventana Ene-Oct % = 
DIVIDE(
    [BEV Ventana Comparable Ene-Oct],
    [Total Ventana Comparable Ene-Oct],
    0
)
```
*Formato:* `0.00%`

#### `[Matriculaciones BEV Año Anterior (YoY)]`
Calcula el volumen de eléctricos en el período homólogo del ejercicio precedente.
```dax
Matriculaciones BEV Año Anterior = 
CALCULATE(
    [Matriculaciones BEV],
    SAMEPERIODLASTYEAR(DimFecha[Fecha])
)
```
*Formato:* `#,##0`

#### `[Crecimiento YoY BEV %]`
Tasa de variación porcentual interanual de matriculaciones BEV.
```dax
Crecimiento YoY BEV % = 
VAR _Actual = [Matriculaciones BEV]
VAR _Anterior = [Matriculaciones BEV Año Anterior]
RETURN
DIVIDE(
    _Actual - _Anterior,
    _Anterior,
    0
)
```
*Formato:* `+0.00%;-0.00%;0.00%`

---

### 6. Indicadores Técnicos Ponderados de Flota BEV

> [!TIP]
> Dado que las columnas técnicas pueden contener nulos o valores 0 en los años más antiguos, las medias están ponderadas rigurosamente utilizando únicamente los registros con datos informados y validados.

#### `[Autonomía Media Homologada BEV (km)]`
```dax
Autonomía Media Homologada BEV (km) = 
DIVIDE(
    SUM(FactMatriculaciones[autonomia_electrica_km_suma]),
    SUM(FactMatriculaciones[matriculaciones_con_autonomia]),
    0
)
```
*Formato:* `#,##0.0 km`

#### `[Potencia Media Homologada BEV (kW)]`
```dax
Potencia Media Homologada BEV (kW) = 
DIVIDE(
    SUM(FactMatriculaciones[kw_itv_suma]),
    SUM(FactMatriculaciones[matriculaciones_con_kw]),
    0
)
```
*Formato:* `#,##0.0 kW`

#### `[Consumo Medio Homologado BEV (Wh/km)]`
```dax
Consumo Medio Homologado BEV (Wh/km) = 
DIVIDE(
    SUM(FactMatriculaciones[consumo_wh_km_suma]),
    SUM(FactMatriculaciones[matriculaciones_con_consumo]),
    0
)
```
*Formato:* `#,##0.0 Wh/km`
