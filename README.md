# DeltaX-GenomeIntelligence
Global plant genomics and agricultural biodiversity intelligence platform.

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
