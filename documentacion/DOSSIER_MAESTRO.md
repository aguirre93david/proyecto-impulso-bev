# DOSSIER MAESTRO

## Proyecto: ¿Quién impulsa realmente el coche eléctrico en España?

**Versión de traspaso:** 1.0 · **Fecha:** 13 de noviembre de 2026\
**Estado:** definición metodológica y reconocimiento de fuentes
completados; extracción y validación integral pendientes.

------------------------------------------------------------------------

## 1. Resumen ejecutivo y propósito del traspaso

Este documento permite que un programador, analista o nueva IA continúe
el proyecto sin depender de conversaciones anteriores. Contiene el
objetivo de investigación, decisiones metodológicas, conocimiento del
fichero MATRABA, estado real del trabajo, arquitectura propuesta,
responsabilidades de cada script, controles de calidad, uso de Google
Antigravity y plan de comunicación en LinkedIn.

**Pregunta central:** ¿Está llegando la electrificación al consumidor
particular o continúa dependiendo principalmente de las matriculaciones
realizadas por empresas y flotas?

La investigación no debe dar por ciertas las hipótesis. El objetivo es
contrastarlas con registros de la DGT y comunicar conclusiones visuales,
reproducibles y prudentes.

### Reglas no negociables

1.  No modificar, sobrescribir ni reutilizar como destino el Parquet,
    DuckDB ni ETL del proyecto anterior.
2.  Leer los TXT originales en modo solo lectura desde su carpeta
    actual.
3.  Crear un proceso independiente y un Parquet nuevo para este
    proyecto.
4.  No inventar datos ni completar valores ausentes sin dejar
    trazabilidad.
5.  No confundir titular registral con comprador económico, conductor,
    usuario final o canal comercial.
6.  Renting es una dimensión transversal, no una tercera categoría
    excluyente de personalidad jurídica.
7.  No avanzar de fase sin presentar resultados y obtener validación del
    usuario.
8.  Antigravity puede proponer y escribir código, pero no debe ejecutar
    operaciones destructivas ni modificar fuentes sin autorización
    explícita.

------------------------------------------------------------------------

## 2. Pregunta, objetivos e hipótesis

### 2.1 Objetivo general

Identificar qué perfiles de titular están impulsando las matriculaciones
de turismos BEV nuevos en España, cómo ha cambiado su contribución desde
2015 y qué papel desempeña el renting.

### 2.2 Objetivos específicos

-   Cuantificar matriculaciones BEV de personas físicas y jurídicas.
-   Medir la penetración BEV dentro de cada grupo de titular.
-   Medir el peso de cada grupo dentro del total de matriculaciones BEV.
-   Analizar la presencia del renting en el mercado BEV y cruzarla con
    personalidad jurídica.
-   Comparar tecnologías elegidas por cada grupo.
-   Identificar marcas y modelos destacados por tipo de titular.
-   Estudiar la evolución temporal y territorial de las diferencias.
-   Contrastar las conclusiones con fuentes sectoriales y oficiales.

### 2.3 Hipótesis a contrastar

-   **H1.** La penetración BEV ha sido históricamente superior entre
    personas jurídicas.
-   **H2.** Las personas físicas han ganado progresivamente peso en las
    matriculaciones BEV.
-   **H3.** El renting desempeña un papel relevante en la expansión del
    BEV.
-   **H4.** Empresas y particulares presentan distribuciones
    tecnológicas diferentes.
-   **H5.** Las marcas y modelos líderes varían según el perfil del
    titular.
-   **H6.** La brecha de penetración BEV entre personas físicas y
    jurídicas evoluciona con la madurez del mercado.

Las hipótesis se aceptan, rechazan o matizan con resultados. No deben
convertirse en titulares antes del análisis.

------------------------------------------------------------------------

## 3. Alcance analítico

### 3.1 Universo principal propuesto

-   País: España.
-   Tipo de vehículo: turismo (`COD_TIPO = 40`).
-   Condición: vehículo nuevo (`IND_NUEVO_USADO = N`).
-   Trámite: matriculación ordinaria (`CLAVE_TRAMITE = 1`), sujeto a
    confirmación con los perfiles reales de los ficheros y la definición
    del universo que se acuerde.
-   Periodo: 2015--2026, hasta el último mes completo disponible en la
    fecha de cierre.
-   Tecnología: BEV como foco; PHEV, REEV, HEV, combustión y otras
    tecnologías como comparación.

**Importante:** el diccionario indica que el fichero incluye varios
trámites (matriculaciones, transferencias, bajas, rematriculaciones,
temporales, prórrogas y pasos de temporal a definitiva). Por ello, no se
debe contar indiscriminadamente cada fila como una matriculación nueva.
El filtro de trámite debe validarse con ejemplos y recuentos antes de
consolidarlo.

### 3.2 Conceptos que no deben mezclarse

-   **Penetración BEV de personas físicas:** BEV de personas físicas /
    todas las matriculaciones elegibles de personas físicas.
-   **Penetración BEV de personas jurídicas:** BEV de personas jurídicas
    / todas las matriculaciones elegibles de personas jurídicas.
-   **Contribución de personas físicas al BEV:** BEV de personas físicas
    / BEV total con titular conocido.
-   **Contribución de personas jurídicas al BEV:** BEV de personas
    jurídicas / BEV total con titular conocido.
-   **Cuota renting dentro de BEV:** BEV destinados a renting / BEV con
    estado renting conocido o conforme a definición validada.
-   **Brecha de penetración:** penetración BEV jurídica menos
    penetración BEV física, expresada en puntos porcentuales.

Siempre mostrar denominadores y cobertura de desconocidos. No presentar
porcentajes sin indicar el universo al que se refieren.

### 3.3 Titular y canal comercial

`PERSONA_FISICA_JURIDICA` identifica si el titular es persona física o
jurídica. No identifica necesariamente el canal de venta (particular,
empresa, RAC, renting, concesionario, flota) ni al usuario final. La
interpretación del post debe limitarse a "titular registral" o
"matriculaciones a nombre de...".

------------------------------------------------------------------------

## 4. Fuentes y conocimiento de los TXT

### 4.1 Fuente primaria

DGT, documento **"Documento de interfaz de Envío de Datos
(Matriculaciones)"**, 20 páginas, facilitado por el usuario. Define los
ficheros: - Mensual: `export_mensual_mat_YYYYMM.txt` - Diario:
`export_mat_YYYYMMDD.txt`

El documento establece que el fichero diario comienza con una línea
informativa: "Vehículos matriculados. Letras de la serie de la última
matrícula asignada: ...". Esa línea no forma parte de los registros de
vehículos. En el fichero mensual dicha línea no aparece.

El resto de líneas contiene registros de trámites. El diccionario define
69 campos de longitud fija. La suma de las longitudes documentadas es
**714 caracteres**. En la inspección preliminar del usuario, los cinco
TXT de muestra mostraron 714 caracteres en todos los registros de datos
y una línea especial de 79 caracteres en los diarios.

**No interpretar 714 como una garantía universal:** comprobar longitud,
codificación, finales de línea y posibles variantes en todos los
ficheros antes de parsear.

### 4.2 Inventario realizado por el usuario

Carpeta de origen facilitada:
`E:\Proyecto_DGT\datos_originales\Historico`

Inventario reportado: - 279 ficheros TXT. - Tamaño total aproximado:
13,33 GB. - 136 ficheros mensuales: enero de 2015 a abril de 2026. - 143
ficheros diarios: 4 de mayo de 2026 a 6 de noviembre de 2026. - No se
detectaron nombres de fichero fuera de los dos patrones esperados. - La
cobertura diaria y la naturaleza de esos ficheros (delta diario,
snapshot o posible solapamiento) aún deben validarse.

No copiar ni mover estos TXT. El nuevo proyecto debe leerlos
directamente y dejar constancia de su ruta en un archivo de
configuración local no versionado.

### 4.3 Inspección preliminar

El usuario inspeccionó cinco ficheros: -
`export_mensual_mat_201501.txt`: 92.551 líneas; 92.550 registros de 714
caracteres y una línea de 79 caracteres. -
`export_mensual_mat_202501.txt`: 125.426 líneas; 125.425 registros de
714 caracteres y una línea de 79 caracteres. -
`export_mensual_mat_202604.txt`: 180.136 líneas; 180.135 registros de
714 caracteres y una línea de 79 caracteres. -
`export_mat_20260504.txt`: 6.071 líneas; 6.070 registros de 714
caracteres y una línea de 79 caracteres. - `export_mat_20261106.txt`:
5.903 líneas; 5.902 registros de 714 caracteres y una línea de 79
caracteres.

El hecho de que el fichero mensual también tenga una línea de 79
caracteres debe investigarse: el diccionario dice que la línea
informativa no aparece en el mensual, así que puede ser una
cabecera/registro de control diferente, un detalle de descarga o una
particularidad del fichero. No asumir que debe eliminarse por longitud
solamente. Inspeccionar su contenido literal y decidir mediante regla
explícita.

### 4.4 Formato de fechas

El diccionario define `FEC_MATRICULA` como `CHAR(8)` con formato
**DDMMYYYY**. La inspección previa intentó interpretar los primeros ocho
caracteres como `%Y%m%d` y obtuvo cero fechas válidas. Ese intento
utilizó el formato incorrecto. Debe probarse `%d%m%Y` y validarse con
muestras conocidas.

`FEC_TRAMITACION`, `FEC_TRAMITE`, `FEC_PRIM_MATRICULACION` y
`FEC_PROCESO` también son fechas DDMMYYYY según el diccionario
(consultar la ficha de campo para confirmar cada una).

------------------------------------------------------------------------

## 5. Diccionario de campos y códigos relevantes

### 5.1 Campos críticos

    Nº Campo                            Longitud Definición / uso
  ---- ------------------------------ ---------- ----------------------------------
     1 FEC_MATRICULA                           8 Fecha matriculación, DDMMYYYY
     2 COD_CLASE_MAT                           1 Clase de matrícula
     3 FEC_TRAMITACION                         8 Fecha de tramitación
     4 MARCA_ITV                              30 Marca
     5 MODELO_ITV                             22 Modelo
     8 COD_TIPO                                2 Tipo de vehículo
     9 COD_PROPULSION_ITV                      1 Propulsión
    20 COD_PROVINCIA_VEH                       2 Provincia domicilio del vehículo
    21 COD_PROVINCIA_MAT                       2 Provincia matriculación
    22 CLAVE_TRAMITE                           1 Tipo de trámite
    25 FEC_PRIM_MATRICULACION                  8 Primera matriculación
    26 IND_NUEVO_USADO                         1 N nuevo / U usado
    27 PERSONA_FISICA_JURIDICA                 1 D física / X jurídica
    29 SERVICIO                                3 Código de servicio
    30 COD_MUNICIPIO_INE_VEH                   5 Municipio INE
    31 MUNICIPIO                              30 Nombre municipio
    32 KW_ITV                                  7 Potencia neta máxima kW
    34 CO2_ITV                                 5 Emisiones CO₂
    35 RENTING                                 1 S renting; N o blanco no renting
    52 CONSUMO_WH_KM_ITV                       4 Consumo eléctrico
    54 CATEGORIA_VEHICULO_ELECTRICO            4 BEV/PHEV/REEV/HEV
    55 AUTONOMIA_VEHICULO_ELECTRICO            6 Autonomía eléctrica

### 5.2 Códigos oficiales confirmados por el diccionario

-   `COD_TIPO = 40`: TURISMO.
-   `COD_PROPULSION_ITV`: `0` gasolina, `1` diésel, `2` eléctrico, `3`
    otros, `4` butano, `5` solar, `6` GLP, `7` GNC, `8` GNL, `9`
    hidrógeno, `A` biometano, `B` etanol, `C` biodiésel.
-   `CLAVE_TRAMITE`: `1` matriculación ordinaria y de ciclomotores; `2`
    transferencia; `3` baja definitiva; `4` baja definitiva Plan Renove;
    `5` rematriculación; `6` baja temporal; `7` baja definitiva por
    exportación/tránsito; `8` matriculación vehículo especial; `9`
    matriculación temporal; `A` prórroga temporal; `B` paso temporal a
    definitiva.
-   `IND_NUEVO_USADO`: `N` nuevo, `U` usado.
-   `PERSONA_FISICA_JURIDICA`: `D` persona física, `X` persona jurídica.
-   `RENTING`: `S` destinado a renting; `N` o blanco no destinado a
    renting.
-   `CATEGORIA_VEHICULO_ELECTRICO`: `PHEV`, `REEV`, `HEV`, `BEV`.

### 5.3 Reglas de tratamiento

-   Conservar siempre el valor bruto original en una capa raw/staging.
-   Crear columnas normalizadas sin borrar el campo bruto.
-   Personalidad vacía/desconocida: **NO imputar a D**. Mantener
    `UNKNOWN`/nulo y medir cobertura.
-   Renting: el diccionario dice N o blanco = no destinado a renting.
    Puede normalizarse a `N` en columna derivada, conservando el bruto y
    documentando que se ha aplicado la definición del diccionario.
-   Categoría eléctrica vacía: no convertir automáticamente a
    gasolina/diésel. Cruzar con propulsión y mantener categoría "sin
    clasificar" si no se puede resolver.
-   Autonomía/consumo vacíos: mantener nulo; no sustituir por cero.
-   Potencia nula representada por `*******`: convertir a nulo numérico,
    conservando raw.
-   Fechas inválidas: registrar en auditoría y no descartarlas
    silenciosamente.
-   Campos de texto: aplicar `strip()` a una columna derivada, pero
    preservar raw.
-   Códigos: mantener como texto para no perder ceros iniciales ni
    códigos alfanuméricos.

### 5.4 Advertencia sobre posiciones

El diccionario contiene longitudes, pero los offsets de extracción deben
calcularse acumulando las 69 longitudes, no copiarse sin revisión del
ETL anterior. En particular, el ETL previo contiene asignaciones que
parecen no coincidir con la numeración del diccionario (por ejemplo, el
campo `SERVICIO` y el campo de personalidad). **No reutilizar sus
offsets sin una prueba campo a campo.**

La suma de las longitudes de los 69 campos del documento es 714. La
configuración de parseo debe contener una tabla de metadatos con número,
nombre, longitud, tipo y formato, y calcular automáticamente `start` y
`end` acumulados. Añadir test que compruebe: - 69 campos. - suma de
longitudes = 714. - último `end` = 714. - muestras de cada campo frente
a las posiciones documentadas.

------------------------------------------------------------------------

## 6. Riesgos metodológicos principales

1.  **Mezcla de trámites:** el fichero contiene más que matriculaciones
    ordinarias. Definir filtro antes de contar.
2.  **Solapamiento mensual/diario:** verificar si los ficheros diarios
    son delta, snapshot o duplicados de otro periodo. No concatenar sin
    prueba.
3.  **Línea de control:** inspeccionar texto literal de la línea de 79
    caracteres; no asumir que es cabecera en todos los tipos de fichero.
4.  **Fechas:** DDMMYYYY, no YYYYMMDD.
5.  **Titular desconocido:** no reasignar nulos a persona física.
6.  **Renting:** blanco es no renting según el diccionario, pero
    conservar raw para auditar.
7.  **Categoría eléctrica vs propulsión:** `COD_PROPULSION=2` no
    sustituye al campo 54 para distinguir BEV/PHEV/HEV/REEV.
8.  **Identificador:** el bastidor se describe como ocho primeros
    caracteres y el resto completado con `*`; no es identificador único
    fiable. No crear una clave única ficticia.
9.  **Duplicados:** medir duplicados exactos y posibles solapamientos
    entre ficheros. No eliminar duplicados sin documentar la regla.
10. **Cobertura histórica:** comprobar desde qué fecha/corte están
    realmente poblados los campos 27, 35, 52, 54 y 55. No asumir
    cobertura completa por definición del diccionario.
11. **Cambios de codificación:** revisar evolución temporal de marcas,
    modelos, campos y códigos.
12. **Territorio:** `COD_PROVINCIA_VEH` es provincia del domicilio del
    vehículo; `COD_PROVINCIA_MAT` es provincia donde se matriculó. Para
    aproximar residencia del titular, usar la primera, explicando el
    alcance.
13. **Turismos:** `COD_TIPO=40` es turismo; no usar "vehículos" de forma
    genérica si el universo es turismo.
14. **Nuevos:** el campo N/U es el indicador calculado para la fecha de
    matriculación. Verificar que no se interpreta como "vehículo recién
    fabricado" sino como nuevo/usado en el momento del trámite.

------------------------------------------------------------------------

## 7. Estado del proyecto a 13/11/2026

### Completado

-   Pregunta de investigación, objetivos e hipótesis definidos.
-   Variables prioritarias identificadas.
-   Estructura de carpetas de origen identificada.
-   Inventario de 279 TXT realizado.
-   Distribución temporal mensual/diaria identificada.
-   Cinco ficheros de muestra inspeccionados.
-   Documento oficial de interfaz MATRABA de 20 páginas leído.
-   Longitud de registro y formatos principales identificados.
-   Decisión de crear un Parquet separado, sin tocar el anterior.

### Pendiente

-   Inspeccionar la línea de 79 caracteres de cada tipo de fichero.
-   Validar cobertura y continuidad de los 143 ficheros diarios.
-   Determinar si los diarios son delta o snapshot y si se solapan con
    mensuales.
-   Construir y probar el layout exacto de 69 campos.
-   Parsear muestras y validar fechas/códigos/posiciones.
-   Definir universo definitivo de matriculaciones.
-   Extraer todos los TXT en lotes.
-   Construir nuevo Parquet.
-   Ejecutar auditoría de calidad y reconciliación de recuentos.
-   Construir modelo Power BI y medidas.
-   Analizar resultados e hipótesis.
-   Contrastar con ANFAC, AER y fuentes oficiales secundarias.
-   Preparar infografía final y publicación.

------------------------------------------------------------------------

## 8. Arquitectura de carpetas recomendada

La estructura propuesta separa datos originales, datos intermedios,
datos procesados, código, auditorías, resultados y documentación.

``` text
E:\Proyecto_Impulso Coche Electrico\
│
├── README.md
├── AGENTS.md
├── requirements.txt
├── .gitignore
├── .env.example
│
├── .agents\
│   ├── rules\
│   │   └── project_rules.md
│   └── workflows\
│       ├── 01_auditar_fuentes.md
│       ├── 02_desarrollar_etl.md
│       ├── 03_auditar_parquet.md
│       └── 04_preparar_linkedin.md
│
├── config\
│   ├── config.example.yaml
│   ├── diccionario_matraba.csv
│   ├── codigos_matraba.json
│   └── provincias_ccaa.csv
│
├── data\
│   ├── raw\                 # no copiar aquí los 13,33 GB; fuente externa solo lectura
│   ├── interim\             # staging DuckDB, manifiestos y ficheros temporales
│   ├── processed\           # Parquet final independiente
│   └── audits\              # informes CSV/JSON/TXT de controles
│
├── src\
│   ├── 00_config.py
│   ├── 01_inventario_txt.py
│   ├── 02_inspeccion_fuentes.py
│   ├── 03_definir_layout_matraba.py
│   ├── 04_parsear_muestras.py
│   ├── 05_validar_periodicidad_y_solapes.py
│   ├── 06_extraer_matraba.py
│   ├── 07_transformar_variables.py
│   ├── 08_construir_parquet.py
│   ├── 09_auditoria_calidad.py
│   ├── 10_generar_tablas_analiticas.py
│   └── 11_exportar_resultados_linkedin.py
│
├── powerbi\
│   ├── README_modelo.md
│   ├── medidas_dax.md
│   └── diccionario_medidas.csv
│
├── outputs\
│   ├── figures\
│   ├── tables\
│   ├── linkedin\
│   └── reports\
│
├── tests\
│   ├── test_layout_matraba.py
│   ├── test_parser.py
│   ├── test_fechas.py
│   ├── test_codigos.py
│   └── test_reglas_calidad.py
│
└── documentacion\
    ├── DOSSIER_MAESTRO.md
    ├── BITACORA_DECISIONES.md
    └── FUENTES_Y_LIMITACIONES.md
```

### 8.1 Función de cada carpeta

-   `config/`: configuración reproducible y diccionarios; separar
    configuración de código.
-   `data/raw/`: reservado para referencias o pequeñas muestras
    autorizadas. Los TXT originales permanecen fuera del proyecto y en
    solo lectura.
-   `data/interim/`: staging, DuckDB temporal, manifiesto, lotes y datos
    aún no aprobados.
-   `data/processed/`: únicamente el Parquet validado para el proyecto.
-   `data/audits/`: informes de integridad, cobertura, duplicados,
    fechas y códigos.
-   `src/`: scripts pequeños, numerados y ejecutables por fases.
-   `powerbi/`: definición del modelo, relaciones y medidas DAX.
-   `outputs/figures/`: gráficos individuales exportados.
-   `outputs/tables/`: tablas agregadas para análisis.
-   `outputs/linkedin/`: infografía y material final.
-   `tests/`: pruebas automáticas de estructura, parseo y reglas.
-   `.agents/`: reglas persistentes y flujos de trabajo de Antigravity.
-   `documentacion/`: decisiones, fuentes, metodología y traspaso.

### 8.2 Archivos de Python: responsabilidad y criterios de aceptación

**`00_config.py`** - Cargar configuración local (ruta TXT, carpetas,
periodo, tamaño de lote, encoding). - Validar que la ruta de origen
existe y es legible. - No incluir rutas personales absolutas en código
versionado; usar `config.local.yaml` ignorado por Git. - No escribir en
la carpeta de origen. - Aceptación: ejecutar configuración muestra rutas
y parámetros; no modifica archivos.

**`01_inventario_txt.py`** - Enumerar TXT, tamaño, fecha de
modificación, patrón de nombre, fecha del fichero y hash opcional. -
Detectar ficheros inesperados, fechas repetidas y huecos
diarios/mensuales. - Exportar `manifest_fuentes.csv`. - Aceptación:
reconciliar 279 ficheros del inventario inicial (si la fuente no ha
cambiado) y explicar cualquier diferencia.

**`02_inspeccion_fuentes.py`** - Inspeccionar primeros/últimos
registros, longitudes, línea de 79 caracteres, codificación, caracteres
no imprimibles y muestras. - Enmascarar bastidor y cualquier dato que no
sea necesario en logs. - Aceptación: informe separado para mensual y
diario; ninguna fila se elimina en esta fase.

**`03_definir_layout_matraba.py`** - Definir los 69 campos a partir del
diccionario oficial. - Calcular offsets acumulados automáticamente. -
Comprobar 69 campos y 714 caracteres. - Guardar `layout_matraba.json` o
CSV con campo, longitud, inicio y fin. - Aceptación: tests de suma y
offsets correctos; revisión manual de los campos críticos.

**`04_parsear_muestras.py`** - Parsear un fichero mensual antiguo, uno
reciente y varios diarios. - Aplicar `DDMMYYYY` a fechas. - Comparar
cada columna con la muestra original por offsets. - Aceptación: informe
de ejemplos, valores válidos, nulos y errores; el usuario valida antes
de extracción completa.

**`05_validar_periodicidad_y_solapes.py`** - Comparar fechas de
registros con fecha del nombre de fichero. - Evaluar si diario es delta,
snapshot o acumulado. - Comparar conteos y huellas de registros entre
ficheros próximos. - Detectar solapes mensuales/diarios y duplicados
exactos. - Aceptación: decisión documentada y aprobada sobre qué
ficheros entran al universo; no deduplicar automáticamente.

**`06_extraer_matraba.py`** - Leer ficheros aprobados en modo solo
lectura. - Parsear en lotes sin cargar los 13,33 GB completos en RAM. -
Añadir metadatos de trazabilidad: fichero origen, tipo de fichero, fecha
de extracción y número de línea. - Guardar staging (DuckDB o Parquet por
lotes). - Aceptación: recuento de líneas leídas = registros parseados +
líneas de control + líneas rechazadas, con desglose.

**`07_transformar_variables.py`** - Limpiar texto, fechas y numéricos
sin perder raw. - Normalizar personalidad, renting y categoría
eléctrica. - Mantener UNKNOWN/nulo cuando el titular no esté
codificado. - Mantener nulos de autonomía/consumo. - Crear flags de
validez y motivo de exclusión. - Aceptación: informe antes/después y
reglas documentadas.

**`08_construir_parquet.py`** - Consolidar staging en un Parquet
independiente. - Tipos compactos y adecuados; fechas como DATE, códigos
como texto. - Particionar solo si aporta valor real; no crear miles de
ficheros pequeños. - Escribir primero a temporal y renombrar al final
tras validación. - Aceptación: Parquet legible, esquema estable,
recuentos reconciliados y archivo anterior intacto.

**`09_auditoria_calidad.py`** - Revisar nulos, categorías, fechas,
rangos, duplicados, cobertura por año, integridad de campos clave. -
Medir disponibilidad de titular y renting por año/mes. - Auditar BEV con
categoría y propulsión cruzadas. - Aceptación: informe reproducible y
lista de incidencias con severidad.

**`10_generar_tablas_analiticas.py`** - Aplicar el universo aprobado. -
Generar agregados por año/mes, titular, renting, tecnología, marca,
modelo y territorio. - Calcular indicadores con denominadores
explícitos. - Exportar tablas CSV/Parquet pequeñas para Power BI y
gráficos. - Aceptación: cifras reconciliadas con el Parquet y tests de
denominadores.

**`11_exportar_resultados_linkedin.py`** - Exportar gráficos/tablas
aprobados en alta resolución y formatos de publicación. - No seleccionar
ni redactar conclusiones automáticamente sin revisión humana. -
Aceptación: todos los gráficos llevan título, periodo, universo, fuente
y nota metodológica cuando aplique.

------------------------------------------------------------------------

## 9. Diseño del proceso de datos

### Fase 0 --- Preparación y seguridad

-   Crear carpeta independiente.
-   Configurar ruta externa de TXT como solo lectura.
-   Crear `.gitignore`.
-   No guardar datos personales, tokens ni claves en Git.
-   Crear rama Git antes de generar código; commits pequeños.

### Fase 1 --- Inventario y reconocimiento

-   Ejecutar scripts 01 y 02.
-   Confirmar nombres, cobertura, cabeceras y longitudes.
-   Inspeccionar la línea de 79 caracteres literal.
-   Confirmar encoding con muestras.
-   No generar Parquet final.

### Fase 2 --- Layout y parser

-   Construir metadatos de 69 campos.
-   Calcular offsets.
-   Probar `DDMMYYYY`.
-   Contrastar muestras.
-   Ejecutar tests automáticos.
-   El usuario valida el resultado.

### Fase 3 --- Semántica de ficheros

-   Investigar los ficheros mensuales y diarios.
-   Verificar qué representa cada fila y cada fecha.
-   Detectar solapes y duplicados.
-   Aprobar lista exacta de ficheros que alimentan la base.
-   No suponer que los diarios son incrementales por su nombre.

### Fase 4 --- Extracción y Parquet

-   Procesar en lotes.
-   Guardar trazabilidad por fichero y línea.
-   Registrar filas válidas, cabeceras, errores y rechazos.
-   Construir Parquet en ubicación nueva.
-   Validar integridad, tamaño, esquema y recuentos.

### Fase 5 --- Universo y calidad

-   Definir turismo, nuevo, trámite y territorio.
-   Revisar cobertura de personalidad y renting por año.
-   Revisar coherencia categoría eléctrica/propulsión.
-   Comprobar el inicio real de cobertura de cada variable.
-   Cuantificar desconocidos; no ocultarlos.

### Fase 6 --- Modelo Power BI

Modelo recomendado inicialmente: - Tabla de hechos
`FactMatriculaciones`. - Dimensión calendario `DimFecha`. - Dimensión
titular `DimTitular`. - Dimensión tecnología `DimTecnologia`. -
Dimensión geográfica `DimTerritorio`. - Dimensión vehículo `DimVehiculo`
(marca/modelo), si el tamaño y la cardinalidad lo justifican.

No crear dimensiones innecesarias ni duplicar la tabla de hechos.
Definir relación 1:\* desde dimensiones a hechos y una tabla calendario
marcada como tabla de fechas.

### Fase 7 --- Análisis

-   Construir primero los indicadores principales.
-   Comparar penetración y contribución por separado.
-   Analizar renting como cruce, no como grupo excluyente.
-   Desglosar marca/modelo solo con cobertura suficiente.
-   Segmentar territorios con denominadores robustos.
-   Contrastar resultados con ANFAC/AER y fuentes oficiales.

### Fase 8 --- Comunicación

-   Identificar 2--4 hallazgos sólidos.
-   Elegir un mensaje central.
-   Diseñar una infografía ejecutiva.
-   Revisar cada cifra y nota metodológica.
-   Preparar texto de LinkedIn y publicación.

------------------------------------------------------------------------

## 10. Indicadores y fórmulas

Sea `PF` = personas físicas, `PJ` = personas jurídicas, `BEV` =
eléctrico de batería, `R` = renting.

  -----------------------------------------------------------------------
  Indicador                           Fórmula
  ----------------------------------- -----------------------------------
  Matriculaciones BEV PF              Conteo elegible con categoría BEV y
                                      titular D

  Matriculaciones BEV PJ              Conteo elegible con categoría BEV y
                                      titular X

  Penetración BEV PF                  BEV PF / todas las matriculaciones
                                      elegibles PF

  Penetración BEV PJ                  BEV PJ / todas las matriculaciones
                                      elegibles PJ

  Peso PF en BEV                      BEV PF / BEV total con titular
                                      conocido

  Peso PJ en BEV                      BEV PJ / BEV total con titular
                                      conocido

  Cuota renting BEV                   BEV con RENTING=S / BEV con renting
                                      clasificable

  Brecha PF-PJ                        Penetración PJ − penetración PF
                                      (pp)

  Crecimiento interanual              (valor año t / valor año t−1) − 1

  Variación acumulada                 (valor final / valor inicial) − 1
  -----------------------------------------------------------------------

**Advertencia de cobertura:** si la personalidad jurídica no está
disponible para ciertos años, no comparar tendencias sin delimitar el
periodo comparable. Publicar cobertura de titular conocido por año y
comprobar sesgos.

### 10.1 Tratamiento de desconocidos

Para la penetración por titular, el denominador incluirá solo filas con
titular D o X. Informar además: - total universo; - total D; - total
X; - total desconocido; - porcentaje de titular conocido.

Si el porcentaje desconocido es material o cambia mucho en el tiempo, el
análisis por titular debe restringirse al periodo con cobertura
aceptable o mostrarse con advertencia explícita.

------------------------------------------------------------------------

## 11. Plan de visualizaciones para LinkedIn

### 11.1 Formato principal

Infografía vertical única, pensada para lectura en móvil: - Lienzo
recomendado: 1200 × 1500 px (4:5). - Jerarquía clara, pocos textos,
cifras grandes. - 2--4 conclusiones, no un dashboard saturado. - Pie con
periodo, universo, fuente DGT y nota metodológica. - No publicar datos
provisionales ni periodos incompletos como si fueran años completos.

### 11.2 Gráficos que deben prepararse

**Gráfico 1 --- "¿Quién matricula los BEV?"** - Barra apilada 100% o
área apilada: contribución PF/PJ al total BEV por año. - Mostrar
desconocidos en una categoría separada en el análisis interno; decidir
si se representa en publicación. - Mensaje: composición del titular
registral.

**Gráfico 2 --- "¿Quién tiene mayor penetración BEV?"** - Líneas de
penetración BEV PF y PJ, 2015--último año/mes completo. - Eje en
porcentaje; anotación de brecha en puntos porcentuales. - Es el gráfico
central del post.

**Gráfico 3 --- "El papel del renting"** - Evolución de cuota renting
dentro de BEV. - Complemento: barra 100% PF/PJ dentro de BEV renting y
no renting, si la calidad de datos lo permite. - No confundir renting
con personalidad jurídica.

**Gráfico 4 --- "Qué tecnologías elige cada perfil"** - Barras apiladas
100% de BEV/PHEV/REEV/HEV/combustión/otros por PF y PJ. - Excluir o
etiquetar "sin clasificar" de forma transparente. - Solo si
categoría/propulsión tienen cobertura suficiente.

**Gráfico 5 --- "Las marcas y modelos de cada perfil"** - Top 5 marcas
BEV PF vs PJ. - Top 5 modelos BEV PF vs PJ. - Preferible small multiples
o dos columnas paralelas; evitar ranking único mezclando perfiles.

**Gráfico 6 --- "España no se electrifica igual" (opcional)** - Mapa por
comunidad autónoma o ranking territorial de penetración BEV. - Usar
provincia del domicilio (`COD_PROVINCIA_VEH`) para aproximar residencia
registral. - Requiere tabla de correspondencia provincia--CCAA y
denominadores estables. - No publicar si faltan territorios o el número
de registros por grupo es demasiado pequeño.

### 11.3 Composición recomendada de la infografía

1.  Titular potente basado en resultado real, no en hipótesis.
2.  Franja superior con 3 KPI: total universo, BEV, penetración BEV.
3.  Gráfico central de penetración PF vs PJ.
4.  Gráfico de contribución PF/PJ a BEV.
5.  Módulo renting.
6.  Mini-ranking marcas/modelos o insight territorial, según calidad.
7.  Caja de 2--3 conclusiones con cifras verificadas.
8.  Fuente y nota metodológica.

No es obligatorio incluir los seis gráficos en la imagen final.
Seleccionar los que expliquen mejor el hallazgo principal. Si hay
demasiada información, convertirlo en carrusel de 4--5 láminas: - 1:
hallazgo central + KPI. - 2: evolución de penetración. - 3: composición
del titular y renting. - 4: marcas/modelos y tecnologías. - 5:
conclusiones, metodología y fuentes.

### 11.4 Reglas editoriales

-   No titular "las empresas impulsan el coche eléctrico" si solo se
    observa titular jurídico.
-   Usar "matriculaciones a nombre de personas físicas/jurídicas".
-   Diferenciar cuota, penetración y crecimiento.
-   Indicar que una matrícula no identifica necesariamente comprador ni
    conductor.
-   Indicar el porcentaje de titular desconocido.
-   Periodo 2026 parcial: cerrar al último mes completo y rotularlo.
-   Citar DGT MATRABA y fuentes externas con fecha de consulta.
-   No publicar comparaciones temporales si hay cambios de cobertura no
    corregidos.

------------------------------------------------------------------------

## 12. Contraste con fuentes externas

Fuentes previstas: - DGT MATRABA: fuente primaria de registros y
campos. - ANFAC: contexto del mercado, matriculaciones y canales. - AER:
estadísticas del renting. - Agencia Tributaria: contexto
fiscal/estadístico cuando sea pertinente. - Otras fuentes oficiales:
INE, MITMS/MITECO, comunidades autónomas, según la pregunta.

Para cada dato externo registrar: - institución; - título exacto de la
publicación/tabla; - URL; - fecha de publicación; - fecha de consulta; -
variable y periodo; - metodología; - limitaciones y diferencia de
universo frente a DGT.

No comparar cifras de ANFAC/AER directamente con DGT sin reconciliar
categorías, periodos, tipos de vehículo y canales.

------------------------------------------------------------------------

## 13. Antigravity: uso recomendado

Google Antigravity se utilizará como copiloto de ingeniería para
generar, revisar, probar y documentar los scripts. No sustituye la
validación analítica del usuario.

### 13.1 Configuración

-   Abrir como workspace únicamente
    `E:\Proyecto_Impulso Coche Electrico`.
-   No añadir como carpeta de workspace la raíz del proyecto DGT antiguo
    si eso permite al agente modificarla.
-   La carpeta de TXT antigua debe ser una fuente externa de solo
    lectura; conceder acceso de lectura solo cuando sea necesario.
-   Activar revisión de cambios/diffs antes de aceptar modificaciones.
-   Usar Git desde el principio.
-   No utilizar permisos de ejecución irrestrictos para procesar datos
    masivos.
-   Mantener `.env`, `config.local.yaml`, datos y resultados privados
    fuera de Git.

Antigravity reconoce reglas de workspace como `AGENTS.md`, `GEMINI.md` y
`.agents/rules/*.md`, y workflows invocables desde `.agents/workflows/`.
Las ubicaciones exactas pueden variar por superficie y versión;
consultar la documentación oficial enlazada en el README.

### 13.2 Cómo trabajar con el agente

Para cada fase: 1. Pedir primero análisis y plan; no pedir "haz todo el
proyecto". 2. Exigir que lea `README.md`, `AGENTS.md`, el dossier y el
diccionario oficial. 3. Pedir que identifique archivos que pretende
crear/modificar. 4. Pedir código pequeño y pruebas. 5. Revisar diff
antes de aceptar. 6. Ejecutar con datos de muestra primero. 7. Revisar
informe de salida y validar con el usuario. 8. Solo entonces pasar a la
fase siguiente.

### 13.3 Prompt inicial recomendado

"Actúa como ingeniero de datos senior especializado en Python, DuckDB y
ficheros de longitud fija. Antes de escribir código, lee README.md,
AGENTS.md, documentacion/DOSSIER_MAESTRO.md y el diccionario MATRABA
disponible. Resume el estado real del proyecto, las decisiones y los
riesgos. No modifiques ningún archivo todavía. Tu primer objetivo es
proponer un plan para auditar los TXT y verificar la línea de control,
longitud 714, 69 campos y fechas DDMMYYYY. No accedas a la carpeta del
proyecto antiguo salvo lectura explícita de los TXT; nunca modifiques
esos archivos, el Parquet anterior ni su DuckDB. Espera aprobación antes
de implementar."

### 13.4 Prompt por tarea

"Implementa exclusivamente la tarea \[X\]. Antes, enumera los archivos
que vas a crear/modificar y el riesgo. Escribe pruebas automatizadas. No
ejecutes sobre los 13,33 GB: usa primero muestras. No borres, muevas ni
sobrescribas datos. Al terminar, informa de cambios, comandos,
resultados de tests, limitaciones y siguiente decisión que necesita
validación humana."

### 13.5 Uso de subagentes

Si la versión de Antigravity ofrece subagentes, delegar tareas
independientes (por ejemplo, revisión del diccionario, pruebas del
parser, revisión de medidas DAX) en ramas/worktrees separados. No
permitir que varios agentes escriban simultáneamente en los mismos
ficheros. Integrar solo después de revisar los diffs y ejecutar pruebas.

------------------------------------------------------------------------

## 14. Plan de trabajo estimado

Estimación orientativa, no compromiso: \| Fase \| Trabajo \| Estimación
\| \|---\|---\|---:\| \| 1 \| Auditoría integral de ficheros y
periodicidad \| 2--4 h \| \| 2 \| Layout y parser de 69 campos \| 2--4 h
\| \| 3 \| Validación de solapes y universo \| 2--3 h \| \| 4 \|
Extracción y nuevo Parquet \| 3--5 h \| \| 5 \| Auditoría y
documentación de calidad \| 2--3 h \| \| 6 \| Modelo Power BI y medidas
\| 3--5 h \| \| 7 \| Análisis, contraste y conclusiones \| 4--6 h \| \|
8 \| Diseño de infografía y publicación \| 3--5 h \| \| **Total
orientativo** \| \| **21--35 h** \|

El plazo puede ampliarse si los diarios son acumulativos, hay cobertura
incompleta o los campos de titular/renting solo existen en parte del
periodo.

------------------------------------------------------------------------

## 15. Primera tarea al retomar el proyecto

No empezar creando el Parquet. La primera tarea debe ser:

**Auditar de forma no destructiva los TXT y confirmar:** 1. contenido
literal de la línea de 79 caracteres en un mensual y un diario; 2.
longitud y encoding de todos los registros; 3. validez de fechas
DDMMYYYY; 4. continuidad de los 143 ficheros diarios; 5. relación entre
fecha de fichero y fecha de los registros; 6. si los diarios son deltas
o snapshots; 7. si hay solapamientos o duplicados con otros ficheros; 8.
campos realmente poblados por año, especialmente 27, 35, 52, 54 y 55.

Entregar un informe y esperar validación del usuario antes de escribir
el parser definitivo o lanzar extracción masiva.

------------------------------------------------------------------------

## 16. Referencias y procedencia

-   DGT, *Documento de interfaz de Envío de Datos (Matriculaciones)*,
    documento oficial facilitado por el usuario, 20 páginas. Fuente de
    estructura, longitudes, formatos y códigos.
-   Documento de definición del proyecto facilitado por el usuario:
    *Proyecto: ¿Quién impulsa realmente el coche eléctrico en España?*
-   Inventario e inspección de TXT: resultados comunicados por el
    usuario en la conversación.
-   Google Antigravity Docs: Rules, Workflows, Getting Started y
    overview. Consultar enlaces actuales en `README.md`.

**Límite documental:** el diccionario define el esquema y las
codificaciones, pero no demuestra si los ficheros diarios son
acumulativos, incrementales o snapshots; eso debe verificarse
empíricamente.
