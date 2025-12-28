# Prompt used to generate initial version

Напиши CLI-инструмент на Python для генерации PDF из HTML-шаблона с помощью WeasyPrint.

## Требования

1) Проектная структура:
- templates/ (HTML-шаблоны)
- data/ (CSV/JSON входные данные)
- output/ (готовые PDF)
Скрипт сам создаёт папки, если их нет.

2) Входные данные:
- CSV в UTF-8.
- Минимальные колонки: invoice_id, invoice_date, customer_name, item, qty, price.
- Один invoice_id может иметь несколько строк item (позиции счёта).

3) Шаблон:
- HTML в templates/invoice.html с placeholders Jinja2:
  {{ invoice_id }}, {{ invoice_date }}, {{ customer_name }}, {{ items|safe }}, {{ total_sum }}.
- items генерируй как HTML-строки <tr>...</tr>.

4) Логика:
- Читает CSV
- Группирует строки по invoice_id
- По выбранному invoice_id подставляет данные в шаблон
- Генерирует PDF через WeasyPrint в output/
- Имя файла: invoice_<invoice_id>.pdf

5) UX:
- CLI выводит доступные invoice_id и предлагает выбрать номер/ввести id.
- После генерации PDF автоматически открывает файл в системе (Windows/macOS/Linux).

6) Надёжность:
- Обработка ошибок: нет файла CSV, нет шаблона, пустые/некорректные данные.
- Учитывай кириллицу: корректный шрифт/кодировка.
- Длинные строки не должны ломать таблицу: добавь перенос/word-wrap в CSS.

Сгенерируй полный код pdf_generator.py, requirements.txt и пример invoice.html.
