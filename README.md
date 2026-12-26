# DeltaX-GenomeIntelligence
Global plant genomics and agricultural biodiversity intelligence platform.

Página: https://carlosvargasm.github.io/DeltaX-GenomeIntelligence/ — comparación de muestras de café con el motor `genomeintel/coffee.py`, genomas de referencia y fuentes.

## Objetivo
Investigación, desarrollo tecnológico, análisis y demostraciones **no comerciales**. Atlas genómico mundial, independiente de CoffeeProbability y reutilizable en otros módulos DeltaX. Aplicación inicial: El Salvador, Perú, República Dominicana y Panamá; **las fuentes y referencias pueden proceder de cualquier país**.

## Estado inicial
Catálogo de 20 fuentes científicas identificadas en la investigación y herramienta local de consulta/validación de metadatos. El catálogo no implica descarga de secuencias, validación molecular ni integración operativa con otros repositorios. No se han incorporado datos genéticos crudos al repositorio público.

```bash
python -m genomeintel validate
python -m genomeintel list --crop cacao
python -m genomeintel list --crop platano --kind genoma
python -m unittest discover -s tests -v
```

Requiere Python 3.10+; sin dependencias externas para este alcance inicial. El programa funciona sin conexión. Los datos de referencia se catalogan en `data/sources.json`.

Ver [plan de integración](docs/PLAN_INTEGRACION.md) y [modelo de procedencia](docs/TRAZABILIDAD.md). No confundir idoneidad climática, apariencia o procedencia geográfica con una identificación genética de una planta individual.

## Datos incorporados — etapa 2

- 12 plastomas completos públicos NCBI RefSeq (1.868.162 pares de bases), comprimidos y verificados por SHA-256, acceso y longitud.
- 12 registros vigentes de ensamblajes nucleares NCBI y seis registros suprimidos conservados como historial, además de la referencia publicada de plátano Batard (AAB). Metadatos solamente; no son FASTA nucleares descargados.
- Panel original CC0 de World Coffee Research, CSV comprimido sin modificar sus bytes originales: 1.420 filas × 45 marcadores, 24 etiquetas varietales literales, 1.390 IDs originales distintos; 30 IDs aparecen dos veces con etiquetas diferentes. Las filas ambiguas no se eliminan: se conserva el número de línea y se informa la anomalía. La página fuente publica 1.424 muestras y 23 variedades; no se presupone que las filas o etiquetas del CSV actualizado equivalgan exactamente a esas cantidades.
- Motor exploratorio de comparación con panel WCR; no produce autenticación molecular validada. Informar concordancia, cobertura, conflictos y empates.

Comandos reproducibles (sin red para verificar los archivos incluidos):

```bash
python -m genomeintel.references verify
python -m genomeintel.coffee validate
python -m genomeintel.coffee compare perfil.json
python -m unittest discover -s tests -v
```

El perfil de entrada es un objeto JSON con IDs del panel y llamadas KASP en formato `A:A`, `A:G`, etc.; las llamadas faltantes se mantienen vacías. Ningún modelo territorial puede inferir directamente la identidad genética individual. La referencia plastidial no representa el genoma nuclear completo ni resuelve por sí sola variedades cuando comparten haplotipos.

Fuentes y licencias: [NCBI GenBank](https://www.ncbi.nlm.nih.gov/genbank/about/) (NCBI no restringe por sí mismo el uso de GenBank; pueden existir derechos específicos de aportantes) y [WCR KASP](https://worldcoffeeresearch.org/es/resources/arabica-ldp-snp-marker-panel) (CC0, cita al creador). Los manifiestos contienen procedencia, identificadores y comprobaciones. El catálogo previo conserva la diferencia entre fuente catalogada y dataset descargado.
