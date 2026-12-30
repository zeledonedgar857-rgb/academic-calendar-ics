"""Convert an academic CSV into an RFC 5545 calendar of all-day events."""
import argparse
import csv
import hashlib
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def escape_text(value):
    return (value.replace('\\', '\\\\').replace('\n', '\\n')
            .replace(';', '\\;').replace(',', '\\,'))


def fold_line(line):
    parts, current, size = [], '', 0
    for char in line:
        width = len(char.encode('utf-8'))
        if size + width > 75:
            parts.append(current)
            current, size = ' ', 1
        current += char
        size += width
    return '\r\n'.join(parts + [current])


def convert(rows, now=None):
    stamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Academic Calendar ICS//ES']
    for number, row in enumerate(rows, 2):
        title = (row.get('titulo') or '').strip()
        subject = (row.get('materia') or '').strip()
        raw_date = (row.get('fecha') or '').strip()
        try:
            day = date.fromisoformat(raw_date)
            if day.isoformat() != raw_date or day == date.max or not title:
                raise ValueError
        except ValueError:
            raise ValueError(f'Fila {number}: se requieren titulo y fecha válida AAAA-MM-DD') from None
        uid = hashlib.sha256(f'{number}\0{title}\0{subject}\0{raw_date}'.encode()).hexdigest()
        lines.extend(['BEGIN:VEVENT', f'UID:{uid}@academic-calendar-ics', f'DTSTAMP:{stamp}',
                      f'DTSTART;VALUE=DATE:{day.isoformat().replace("-", "")}',
                      f'DTEND;VALUE=DATE:{(day + timedelta(days=1)).isoformat().replace("-", "")}',
                      'SUMMARY:' + escape_text(title.replace('\r\n', '\n').replace('\r', '\n')),
                      'DESCRIPTION:' + escape_text(subject.replace('\r\n', '\n').replace('\r', '\n')), 'END:VEVENT'])
    lines.append('END:VCALENDAR')
    return '\r\n'.join(map(fold_line, lines)) + '\r\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entrada', type=Path, help='CSV con titulo, materia y fecha')
    parser.add_argument('salida', type=Path, help='Archivo .ics de destino (debe ser nuevo)')
    args = parser.parse_args()
    try:
        with args.entrada.open(encoding='utf-8-sig', newline='') as source:
            reader = csv.DictReader(source)
            if not {'titulo', 'materia', 'fecha'} <= set(reader.fieldnames or []):
                raise ValueError('Faltan columnas: titulo, materia, fecha')
            result = convert(reader)
        with args.salida.open('x', encoding='utf-8', newline='') as target:
            target.write(result)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(f'Calendario creado en {args.salida}')


if __name__ == '__main__':
    main()
