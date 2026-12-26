# Plan de integración
1. Catálogo global de fuentes y condiciones de uso. Estado: catálogo inicial, términos pendientes por archivo.
2. Inventario de genomas de referencia por especie, cultivar, accesión y versión (NCBI/portales especializados).
3. Descargar muestras de archivos autorizados, verificar integridad, tamaño, formato y origen, y registrar manifiesto. No duplicar datasets ni publicar archivos de terceros sin permiso.
4. Normalizar FASTA, GFF3, VCF, SNP, datos de pasaporte y fenotipos, manteniendo identificadores originales.
5. Importar perfiles de referencia de café, cacao, Musa y otros cultivos; documentar cobertura, ploidía y marcadores.
6. Desarrollar comparación genética con umbrales validados, controles de calidad, incertidumbre y opción de resultado no concluyente.
7. Enlazar germoplasma y fenotipos; separar datos geográficos, procedencia y ubicación actual.
8. Integrar características agronómicas con clima, suelo (SoilGrids), agua y altitud; separar idoneidad territorial de evidencia molecular.
9. Exponer API común para CoffeeProbability, NatureIntelligence, Biodiversity y DeltaX AI; no duplicar almacenamiento.
10. Validar resultados contra referencias independientes y muestras autorizadas reales; medir cobertura y desempeño por especie y variedad.
11. Construir atlas interactivo con fichas, mapas de procedencia, árbol de linajes y visor genómico.
12. Automatizar versionado, pruebas de regresión y auditoría de datos.

No imponer que las referencias correspondan al mismo país, ni restricciones comerciales a la finalidad de uso no comercial de DeltaX. Respetar las condiciones reales de cada fuente; catálogo, accesión, secuencia y perfil molecular son entidades diferentes. No utilizar imágenes satelitales como confirmación de ADN.

## Evidencia de avance de etapa 2
Se recuperaron y verificaron doce plastomas RefSeq, metadatos de doce ensamblajes actuales y seis suprimidos, y un panel CC0 WCR. Se añadieron herramientas de integridad y concordancia exploratoria. Continúan pendientes las descargas de secuencias nucleares completas, importación VCF/GFF3, perfiles de otros cultivos, calibración y validación independiente, API e interfaz. El panel WCR presenta colisiones de identificadores y diferencias entre la descripción y el archivo descargado; no tratar los conflictos como datos confirmados de identidad.
