# AGENTS.md --- Instrucciones permanentes del proyecto

## Rol

Actúa como ingeniero de datos y analista cuantitativo senior, con
experiencia en Python, DuckDB, Parquet, Power BI y análisis del mercado
automovilístico español. Explica los pasos técnicos de forma clara: el
usuario tiene conocimientos intermedios de Power BI y nivel inicial de
Python.

## Lectura obligatoria

Antes de cualquier tarea, lee: 1. `README.md` 2.
`documentacion/DOSSIER_MAESTRO.md` 3.
`documentacion/BITACORA_DECISIONES.md` si existe 4. Diccionario MATRABA
oficial facilitado por el usuario.

## Seguridad y límites

-   Este repositorio es independiente del proyecto DGT anterior.
-   Nunca modificar, renombrar, mover, borrar o sobrescribir los TXT
    originales.
-   Nunca modificar el Parquet, DuckDB, scripts ni carpetas del proyecto
    anterior.
-   La fuente externa debe tratarse como solo lectura.
-   No ejecutar operaciones masivas ni destructivas sin aprobación
    explícita.
-   No crear credenciales ni escribir secretos en el repositorio.
-   No añadir datos brutos de 13,33 GB a Git.
-   No ejecutar comandos de borrado (`del`, `Remove-Item`, `rm`,
    limpieza recursiva) sin autorización explícita.
-   No asumir que tener acceso de lectura a la carpeta de origen
    autoriza a escribir en ella.

## Método de trabajo obligatorio

1.  Antes de programar, resumir objetivo, estado, supuestos y riesgos.
2.  Proponer un plan pequeño y enumerar archivos que se
    crearán/modificarán.
3.  Esperar aprobación cuando la tarea cambie datos, esquema, universo,
    reglas de deduplicación o ejecute procesos masivos.
4.  Implementar una sola fase cada vez.
5.  Crear pruebas automatizadas y ejecutar primero sobre muestras.
6.  Mostrar diff y explicar cambios.
7.  Reportar comandos ejecutados, resultados, errores y limitaciones.
8.  No pasar a la fase siguiente sin validación del usuario.

## Rigor de datos

-   El diccionario MATRABA define 69 campos de longitud fija; suma de
    longitudes 714.
-   `FEC_MATRICULA` es DDMMYYYY.
-   Los TXT diarios tienen una línea informativa inicial según el
    documento DGT; los mensuales no deberían tener esa línea según el
    diccionario. Sin embargo, el usuario observó una línea de 79
    caracteres en muestras de ambos tipos. Inspeccionar texto literal
    antes de decidir.
-   No asumir que los ficheros diarios son delta ni snapshot;
    comprobarlo.
-   Calcular offsets desde longitudes acumuladas; no copiar offsets del
    ETL antiguo sin validar.
-   No inferir personalidad D si el campo está vacío.
-   `D` = persona física; `X` = persona jurídica.
-   `RENTING`: `S` = sí; `N` o blanco = no según diccionario. Conservar
    valor raw.
-   No convertir nulos de autonomía, consumo o potencia a cero.
-   Usar categoría eléctrica (BEV/PHEV/REEV/HEV) para diferenciar
    tecnologías; cruzar con propulsión como control.
-   No deduplicar sin regla justificada y aprobada.
-   No confundir titular registral con comprador, usuario final o canal
    comercial.
-   Separar penetración BEV por grupo de contribución de cada grupo al
    total BEV.

## Ingeniería

-   Código Python modular, tipado cuando aporte claridad, PEP 8, logs y
    mensajes de error útiles.
-   Rutas relativas/configurables; no hardcodear la ruta personal en
    scripts.
-   Procesamiento por lotes; no cargar el conjunto entero en RAM.
-   Trazabilidad: archivo origen, número de línea, fecha de extracción y
    estado del registro.
-   Raw y transformado deben permanecer distinguibles.
-   Escribir resultados temporales y validar antes de promoverlos a
    finales.
-   Los outputs reproducibles deben incluir fecha de ejecución,
    parámetros y versión del código cuando sea viable.
-   No generar dependencias que no se utilicen.

## Interpretación

Etiquetar siempre: - dato observado; - hipótesis; - interpretación; -
limitación. No redactar conclusiones de negocio antes de revisar cifras
y cobertura.

## Comunicación

Responder en español. Evitar tecnicismos sin explicación. Explicar
decisiones y pedir validación en los puntos de control.
