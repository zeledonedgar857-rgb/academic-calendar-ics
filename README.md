# Academic Calendar ICS

Herramienta de Python para convertir una agenda académica en un calendario `.ics` que se puede importar en aplicaciones de calendario. Funciona localmente y no requiere servicios externos. Es un proyecto independiente inspirado en necesidades de organización académica.

## Uso

Requiere Python 3.9 o posterior. Desde esta carpeta ejecuta

```bash
python3 academic_calendar.py example.csv agenda.ics
```

El CSV debe estar en UTF-8 y tener las columnas `titulo`, `materia` y `fecha`. Usa fechas `AAAA-MM-DD`. Cada fila crea un evento de día completo. La salida debe ser un archivo nuevo para evitar sobrescribir datos. Los identificadores se mantienen al repetir la misma entrada en el mismo orden.

## Pruebas

```bash
python3 -m unittest -v
```

## Alcance

Esta versión exporta eventos de día completo. No incluye sincronización automática, horarios ni conexión con Yaskly. El archivo generado puede contener información personal. Compártelo solo con quien corresponda.

## Contribuir

Puedes proponer mejoras mediante incidencias y solicitudes de cambios cuando el repositorio esté publicado. Describe el problema y aporta un ejemplo sin datos personales.

## Licencia

MIT. Consulta `LICENSE`.
