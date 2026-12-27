# Bitácora de Decisiones Técnicas y Metodológicas
## Proyecto: ¿Quién impulsa realmente el coche eléctrico en España? (2015–2026)

Este documento registra cronológicamente las decisiones de arquitectura de datos, diseño de software, validaciones forenses y criterios analíticos adoptados a lo largo de las Fases 0 a 7 del proyecto.

---

### Decisión 1: Aislamiento Total del Repositorio y Fuente Externa de Solo Lectura
- **Fecha:** Fase 0 y Fase 1.
- **Contexto:** Existía un proyecto anterior con código heterogéneo y ficheros DuckDB/Parquet previos. Los 13,35 GB de ficheros `.txt` brutos (283 ficheros entre mensuales y diarios) se alojan externamente en `E:\Proyecto_DGT\datos_originales\Historico`.
- **Decisión:** 
  1. Mantener este repositorio (`E:\Proyecto_Impulso Coche Electrico`) con independencia absoluta.
  2. Tratar la carpeta externa de TXT como **estrictamente de solo lectura** (`read-only`). Queda prohibido modificar, mover, borrar o renombrar cualquier fichero fuente.
  3. No compartir bases de datos ni scripts con el proyecto anterior para garantizar reproducibilidad e integridad forense.

---

### Decisión 2: Cálculo Matemático Acumulado de Offsets Oficiales (69 Campos / 714 Caracteres)
- **Fecha:** Fase 2.
- **Contexto:** En scripts antiguos se detectaron discrepancias posicionales (por ejemplo, `MARCA_ITV` definida con 30 caracteres en lugar de los 35 oficiales del manual DGT).
- **Decisión:** 
  1. Descartar cualquier offset hardcodeado heredado.
  2. Implementar un cálculo matemático acumulativo estricto ($start_i = \sum_{j=0}^{i-1} len_j$) a partir de las longitudes de la Tabla 1 del diccionario oficial MATRABA (20 páginas).
  3. Validar mediante tests unitarios que la longitud acumulada total es exactamente 714 caracteres y que los 69 campos son contiguos y disjuntos (`test_layout_matraba.py`).

---

### Decisión 3: Validación Forense de Cabeceras y Registros Truncados en 2015
- **Fecha:** Fase 1 y Fase 4.
- **Contexto:** La DGT introduce en los ficheros diarios una cabecera de control que comienza por `'Vehículos matriculados.'`. En los mensuales no debería figurar según el manual, pero se constató empíricamente su presencia en varios periodos. Además, en los mensuales de junio y julio de 2015 (`export_mensual_mat_201506.txt` y `export_mensual_mat_201507.txt`) se detectaron exactamente 7.540 líneas truncadas (con longitud < 714 caracteres).
- **Decisión:**
  1. Implementar en el parser una validación de cabecera automática que detecte y salte la línea informativa sin emitir error.
  2. Diseñar un gestor de rechazos que registre en log cualquier línea corrupta o truncada sin detener la ingesta masiva. Se rechazaron exactamente las 7.540 líneas anómalas de 2015, logrando un 100% de éxito en los 20.039.674 registros válidos restantes.

---

### Decisión 4: Demostración Empírica de Ficheros Diarios como Deltas Puros
- **Fecha:** Fase 3.
- **Contexto:** Se desconocía si los 143 ficheros diarios de 2026 constituían deltas acumulativos, snapshots de stock o deltas incrementales.
- **Decisión:**
  1. Se calcularon hashes criptográficos SHA-256 de las líneas de 714 caracteres entre días consecutivos (mayo y noviembre de 2026).
  2. Se cruzó el mensual de abril 2026 (`export_mensual_mat_202604.txt`) contra los diarios de mayo 2026.
  3. Resultado: **0 solapes exactos**. Cada fichero diario representa un delta puro de trámites procesados en esa jornada específica (`FEC_PROCESO = fecha_archivo`). Esto habilitó la ingesta conjunta y directa de 136 mensuales cerrados y 147 diarios sin riesgo de duplicidad de matrículas.

---

### Decisión 5: Pipeline Incremental por Lotes y Consolidación Atómica en DuckDB
- **Fecha:** Fase 4.
- **Contexto:** Procesar 13,35 GB de texto plano en memoria RAM desbordaría el entorno. Además, el pipeline debe poder absorber los futuros diarios de cierre de mes de forma inmediata.
- **Decisión:**
  1. Arquitectura en dos pasos: `06_extraer_matraba.py` procesa fichero a fichero hacia Parquets intermedios en `data/interim/lotes/`, registrando un estado hash en `data/interim/estado_ingesta.json`.
  2. `08_construir_parquet.py` consolida todos los lotes en `data/processed/matriculaciones_matraba.parquet` (609,54 MB, ZSTD) mediante escritura atómica (`.tmp` y rename) y verificación de recuentos.

---

### Decisión 6: Delimitación Rigurosa del Universo Analítico de Estudio
- **Fecha:** Fase 5.
- **Contexto:** El fichero MATRABA contiene trámites de bajas, transferencias, rematriculaciones, vehículos agrícolas, ciclomotores y camiones pesados. Contar filas brutas distorsionaría la tasa de adopción del vehículo eléctrico.
- **Decisión:**
  1. Restringir el universo a:
     - `COD_TIPO = '40'` (Turismo).
     - `IND_NUEVO_USADO = 'N'` (Vehículo Nuevo).
     - `CLAVE_TRAMITE = '1'` (Matriculación Ordinaria).
     - Titular conocido: `titular_tipo IN ('FISICA', 'JURIDICA')`.
  2. Universo resultante: exactamente **12.769.125 turismos nuevos** y **440.287 turismos BEV nuevos** entre 2015 y el 12 de noviembre de 2026*.
  3. Cobertura de titularidad y renting: **100,00%** en el universo de estudio.

---

### Decisión 7: Normalización Canónica de Marcas y Modelos y Optimización de UDFs
- **Fecha:** Fase 6 y 7.
- **Contexto:** En ITV conviven registros comerciales dispersos (ej. `KONA, KAUAI`, `BMW I`, `NUEVO CITROEN`, `RENAULT 5 E-TECH ELECT`). Ejecutar UDFs de Python fila a fila sobre 12,7 millones de filas ralentizaba la exportación.
- **Decisión:**
  1. Diseñar el normalizador canónico `normalizar_marca_modelo()`.
  2. Aplicar un patrón de preagrupación SQL en DuckDB (`WITH distinct_raw AS (SELECT DISTINCT marca_itv, modelo_itv ...)`), ejecutando la normalización solo sobre los ~5.000 pares únicos y luego agrupando en C++, reduciendo el tiempo de procesamiento de 3 minutos a menos de 5 segundos.

---

### Decisión 8: Arquitectura en Estrella para Power BI y Transversalidad del Renting
- **Fecha:** Fase 6 y 7.
- **Contexto:** El renting no es una tercera categoría de personalidad jurídica; es un canal financiero/operativo transversal donde el 99,8% de los titulares son jurídicos y una pequeña fracción residual son personas físicas.
- **Decisión:**
  1. Diseñar un modelo estrella relacional $1:*$ con `FactMatriculaciones` (agregada a grano diario/provincia/titular/tecnología/vehículo en 37,92 MB) y 5 dimensiones disjuntas (`DimFecha`, `DimTitular`, `DimTecnologia`, `DimTerritorio`, `DimVehiculoTop`).
  2. Distinguir formalmente en todas las métricas:
     - **Penetración BEV:** $\text{BEV}_{\text{grupo}} / \text{Total}_{\text{grupo}}$
     - **Contribución al BEV:** $\text{BEV}_{\text{grupo}} / \text{Total BEV}$

---

## Procedimiento de Actualización Futura (Cierre Noviembre 2026)

Cuando se disponga de los ficheros diarios restantes de noviembre 2026 (del 13/11/2026 al 30/11/2026 en `ruta_origen_txt`), el sistema se actualizará de forma 100% automatizada e incremental ejecutando únicamente estos 3 comandos en PowerShell:

```powershell
# 1. Ingesta incremental (solo procesa los .txt nuevos sin reparsear los 283 anteriores)
python src/06_extraer_matraba.py

# 2. Reconstrucción atómica del Parquet consolidado y validación de integridad
python src/08_construir_parquet.py

# 3. Regeneración de tablas analíticas, modelo Power BI, infografía y figuras de LinkedIn
python src/10_generar_tablas_analiticas.py
python src/11_exportar_resultados_linkedin.py
```
