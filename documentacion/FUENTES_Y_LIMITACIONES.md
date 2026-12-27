# Fuentes, Metodología Forense y Limitaciones Analíticas
## Proyecto: ¿Quién impulsa realmente el coche eléctrico en España? (2015–2026)

Este documento detalla el origen de los datos primarios de la Dirección General de Tráfico (DGT), los hallazgos técnicos derivados del análisis forense de los ficheros MATRABA, los sesgos territoriales identificados y las limitaciones interpretativas que deben acompañar a cualquier conclusión pública.

---

### 1. Fuente Primaria: Ficheros DGT MATRABA

La fuente primaria del estudio está compuesta por **283 ficheros de microdatos de matriculación** facilitados por la DGT correspondientes al periodo 2015–2026:
- **136 Ficheros Mensuales:** `export_mensual_mat_YYYYMM.txt` (de enero de 2015 a abril de 2026).
- **147 Ficheros Diarios:** `export_mat_YYYYMMDD.txt` (de mayo de 2026 al 12 de noviembre de 2026).
- **Volumen Total:** 13,35 GB de texto plano en codificación `latin-1`.
- **Estructura:** Fichero de texto posicional de **longitud fija (714 caracteres por registro)** con 69 campos oficiales, desde `FEC_MATRICULA` (caracteres 1 a 8) hasta `FEC_PROCESO` (caracteres 707 a 714).

---

### 2. Hallazgos Forenses sobre los Ficheros Fuente

#### 2.1 Offsets Oficiales vs. Código Heredado
La auditoría del layout oficial (Tabla 1 del *Documento de interfaz de Envío de Datos*, 20 páginas) demostró que algunos scripts analíticos del sector automovilístico arrastran errores en las posiciones relativas (por ejemplo, asignar 30 caracteres a `MARCA_ITV` en lugar de los 35 oficiales).  
En este proyecto, las posiciones se calcularon estrictamente mediante acumulación matemática de longitudes:
- `FEC_MATRICULA`: `[0:8]`
- `CLAVE_TRAMITE`: `[14:15]`
- `COD_TIPO`: `[20:22]`
- `MARCA_ITV`: `[22:57]`
- `MODELO_ITV`: `[57:79]`
- `COD_PROPULSION_ITV`: `[97:98]`
- `IND_NUEVO_USADO`: `[105:106]`
- `PERSONA_FISICA_JURIDICA`: `[106:107]`
- `RENTING`: `[405:406]`
- `CATEGORIA_VEHICULO_ELECTRICO`: `[458:462]`
- `FEC_PROCESO`: `[706:714]`

#### 2.2 Incidencia de Registros Truncados en 2015
Durante la extracción masiva se detectó una anomalía histórica concentrada en dos ficheros mensuales del año 2015:
- `export_mensual_mat_201506.txt`: 3.770 líneas con longitud inferior a 714 caracteres (truncadas).
- `export_mensual_mat_201507.txt`: 3.770 líneas con longitud inferior a 714 caracteres (truncadas).
- **Total anomalías:** Exactamente 7.540 registros rechazados.
- **Acción:** Estas líneas fueron aisladas en los logs de auditoría sin interrumpir el proceso. Todas las demás líneas de los 283 ficheros (20.039.674 registros) cumplieron estrictamente la longitud de 714 caracteres.

#### 2.3 Naturaleza de los Ficheros Diarios (Deltas Puros)
Mediante análisis de huella digital criptográfica (hashing SHA-256) de líneas completas y cruce de claves compuestas (`FEC_MATRICULA` + `BASTIDOR_ITV` + `CLAVE_TRAMITE` + `FEC_PROCESO`), se demostró que:
1. No existe repetición de registros entre días consecutivos.
2. No existe solape entre el último mensual (`202604`) y el primer diario (`20260504`).
3. Los ficheros diarios son **deltas incrementales puros**, lo que valida la integración unificada de la serie histórica sin necesidad de deduplicaciones artificiales entre ficheros.

---

### 3. Regla de No-Deduplicación de Flotas

Se evaluó si convenía deduplicar registros por número de bastidor (`BASTIDOR_ITV` o hash del bastidor).  
**Decisión Metodológica:** **NO DEDUPLICAR.**  
**Justificación:**  
Cada registro presente en el universo de estudio cumple:
- `COD_TIPO = '40'` (Turismo).
- `IND_NUEVO_USADO = 'N'` (Vehículo Nuevo).
- `CLAVE_TRAMITE = '1'` (Matriculación Ordinaria).

En la operativa de tráfico, un mismo bastidor puede generar una rematriculación o un cambio de titularidad meses o años después, pero esos trámites adicionales quedan excluidos automáticamente mediante el filtro `CLAVE_TRAMITE = '1'`. Aplicar una deduplicación heurística por bastidor eliminaría matriculaciones legítimas de flotas comerciales o vehículos de sustitución legalmente matriculados en periodos distintos, introduciendo un sesgo de subconteo artificial.

---

### 4. Sesgo Territorial y Distorsión Fiscal del IVTM (Impuesto de Tracción Mecánica)

El análisis provincial (`outputs/tables/05_territorio_ccaa_provincias.csv`) reveló una concentración estructural anómala:
- La **Comunidad de Madrid** concentra el **37,30%** de todas las matriculaciones de turismos de España y el **92,31%** de todas las matriculaciones de renting del país.
- Sin embargo, dentro de Madrid, la penetración de personas jurídicas en turismos es del 77,3% frente a un 22,7% de particulares.

#### Causas de la Distorsión:
1. **Sede Social de Grandes Flotistas:** Las principales compañías de renting, leasing y operadores de flotas corporativas tienen su sede fiscal en la Comunidad de Madrid.
2. **Paraísos Fiscales del IVTM:** Municipios madrileños como **Venturada, Robledo de Chavela, Moralzarzal, Patones o Las Rozas** aplican las tarifas mínimas legales permitidas del Impuesto sobre Vehículos de Tracción Mecánica (IVTM). Esto atrae la matriculación masiva de decenas de miles de vehículos de empresa y renting que físicamente circulan por toda la geografía española.
3. **Implicación Analítica:** Para medir el pulso real de la adopción del vehículo eléctrico por parte de la ciudadanía, la métrica territorial más limpia y no distorsionada por el efecto sede es la **Penetración BEV en Personas Físicas (`penetracion_bev_fisica_pct`)**. Bajo este indicador, **Navarra** lidera España con un **7,09%**, seguida de Madrid (5,18%) e Illes Balears (4,84%).

---

### 5. Limitación Conceptual Crítica: Titular Registral vs. Usuario Económico Final

> [!CAUTION]
> **Advertencia de Rigor Conceptual:**  
> En los microdatos de la DGT, la variable `PERSONA_FISICA_JURIDICA` clasifica administrativamente el nombre del titular del permiso de circulación (`D` = Persona Física, `X` = Persona Jurídica).  
> **Esta titularidad administrativa NO equivale necesariamente al comprador económico, al conductor habitual ni al canal comercial de venta.**

#### Desgloses que deben tenerse en cuenta:
1. **Renting a Particulares:** Un consumidor particular que suscribe un contrato de renting para su uso personal figura en el registro de la DGT como **Persona Jurídica (X)** y con la marca de **Renting (S)** a nombre de la compañía financiera propietaria del vehículo. Por tanto, parte del volumen asignado a personas jurídicas corresponde a demanda real de hogares particulares.
2. **Vehículos de Empresa con Uso Privado:** Empleados y directivos que disponen de vehículo corporativo como retribución en especie lo utilizan como turismo familiar particular, aunque legalmente sea titularidad de la empresa.
3. **Autónomos:** Los profesionales autónomos pueden matricular a su nombre personal (D) vehículos destinados a su actividad económica.
4. **Conclusión:** Las afirmaciones públicas del proyecto deben expresarse con prudencia técnica: *"matriculaciones a nombre de personas físicas/jurídicas"* o *"titularidad registral"*, evitando titulares sensacionalistas que asuman identidad perfecta entre titular y conductor.

---

### 6. Tratamiento del Periodo Parcial 2026*

- Los datos del año 2026 cubren del 2 de enero al 12 de noviembre de 2026 (10 meses completos y 9 días hábiles de noviembre).
- **Regla:** Queda terminantemente prohibido presentar el año 2026 como un ejercicio cerrado o comparar directamente volúmenes absolutos de 2026 contra años completos anteriores sin advertirlo.
- **Solución implementada:**
  1. Rotulación obligatoria de **`2026*`** con llamada a pie de página (`* Periodo parcial con corte a 12/11/2026`).
  2. Uso de la ventana homogénea comparable **Enero–Octubre (`EsVentanaComparableEneOct`)** para calcular tasas de variación interanual (YoY) estacionalmente neutras (Ene–Oct 2025 vs. Ene–Oct 2026).
