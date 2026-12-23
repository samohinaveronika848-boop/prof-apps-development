"""Фактические данные одного года. Обработка без зависимости от Qt."""
import csv
import io
import re
from decimal import Decimal
from model import MONTHS

FIELDS = ('Месяц', 'Выручка', 'Расходы')
HEADERS = ('Месяц', 'План, ₽', 'Факт, ₽', 'Отклонение, ₽', 'Выручка факт, ₽', 'Расходы факт, ₽')


def load_actuals(path):
    with open(path, 'rb') as src:
        payload = src.read(500001)
    if len(payload) > 500000:
        raise ValueError('Файл превышает 500 000 байт.')
    try:
        text = payload.decode('utf-8-sig')
    except UnicodeError as ex:
        raise ValueError('Сохраните таблицу в кодировке UTF-8.') from ex
    reader = csv.DictReader(io.StringIO(text, newline=''), delimiter=';', strict=True)
    records = {}
    try:
        if reader.fieldnames != list(FIELDS):
            raise ValueError('Первая строка должна быть «Месяц;Выручка;Расходы».')
        for row in reader:
            prefix = f'Строка {reader.line_num}. '
            if None in row or None in row.values():
                raise ValueError(prefix + 'Требуются три столбца.')
            month = row['Месяц'].strip()
            if not re.fullmatch(r'0?[1-9]|1[0-2]', month):
                raise ValueError(prefix + 'Месяц должен быть числом от 1 до 12.')
            month = int(month)
            if month in records:
                raise ValueError(prefix + f'Месяц {month} указан повторно.')
            amounts = []
            for field in FIELDS[1:]:
                value = row[field].strip().replace(',', '.')
                if not re.fullmatch(r'[0-9]{1,18}(?:[.][0-9]{1,2})?', value):
                    raise ValueError(prefix + field + ' — неотрицательная сумма без пробелов, до двух знаков после запятой.')
                amounts.append(Decimal(value))
            records[month] = tuple(amounts)
    except csv.Error as ex:
        raise ValueError(f'Строка {reader.line_num}. Ошибка структуры CSV.') from ex
    if not records:
        raise ValueError('Добавьте данные хотя бы за один месяц.')
    return records


def compare(actuals, forecast_rows):
    """Факт минус выбранный прогноз, только за загруженные месяцы."""
    rows = []
    for month, (income, cost) in sorted(actuals.items()):
        planned = forecast_rows[month - 1]['profit']
        net = income - cost
        rows.append((month, planned, net, net - planned, income, cost))
    return rows


def encode_csv(rows, template=False):
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, delimiter=';')
    writer.writerow(FIELDS if template else HEADERS)
    for row in rows:
        writer.writerow([row[0], '', ''] if template else [row[0]] + [format(x, '.2f').replace('.', ',') for x in row[1:]])
    return buf.getvalue().encode('utf-8-sig')
