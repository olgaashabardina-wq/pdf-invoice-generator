import os
import sys
import subprocess
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
OUTPUT_DIR = BASE_DIR / "output"

CSV_PATH = DATA_DIR / "invoices.csv"
TEMPLATE_NAME = "invoice.html"


def ensure_dirs() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    TEMPLATES_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)


def open_file(path: Path) -> None:
    """Открыть файл в системе (Windows/macOS/Linux)."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=False)
        else:
            subprocess.run(["xdg-open", str(path)], check=False)
    except Exception:
        # Не критично для генерации, просто не открылось
        pass


def money(value) -> str:
    try:
        return f"{float(value):,.2f}".replace(",", " ").replace(".00", "")
    except Exception:
        return str(value)


def render_items_table(rows: pd.DataFrame) -> tuple[str, float]:
    """Собирает HTML-строки таблицы и считает итог."""
    items_html = []
    total = 0.0

    for _, r in rows.iterrows():
        name = str(r["item"])
        qty = float(r["qty"])
        price = float(r["price"])
        line_sum = qty * price
        total += line_sum

        items_html.append(
            "<tr>"
            f"<td>{name}</td>"
            f"<td style='text-align:right'>{money(qty)}</td>"
            f"<td style='text-align:right'>{money(price)}</td>"
            f"<td style='text-align:right'>{money(line_sum)}</td>"
            "</tr>"
        )

    return "\n".join(items_html), total


def load_csv(path: Path) -> pd.DataFrame:
    # UTF-8. Если вдруг будет CSV из Excel в cp1251 — скажешь, добавлю авто-детект.
    df = pd.read_csv(path, encoding="utf-8")

    required = {"invoice_id", "invoice_date", "customer_name", "item", "qty", "price"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"В CSV не хватает колонок: {', '.join(sorted(missing))}")

    return df


def build_pdf(invoice_id: str, df: pd.DataFrame) -> Path:
    # данные по выбранному счёту
    rows = df[df["invoice_id"].astype(str) == str(invoice_id)].copy()
    if rows.empty:
        raise ValueError(f"Не найден invoice_id={invoice_id} в {CSV_PATH.name}")

    # берём общие поля из первой строки
    first = rows.iloc[0]
    invoice_date = str(first["invoice_date"])
    customer_name = str(first["customer_name"])

    items_html, total = render_items_table(rows)

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = env.get_template(TEMPLATE_NAME)

    html_str = template.render(
        invoice_id=invoice_id,
        invoice_date=invoice_date,
        customer_name=customer_name,
        items=items_html,
        total_sum=money(total),
    )

    out_path = OUTPUT_DIR / f"invoice_{invoice_id}.pdf"
    HTML(string=html_str, base_url=str(BASE_DIR)).write_pdf(str(out_path))
    return out_path


def choose_invoice_id(df: pd.DataFrame) -> str:
    ids = sorted(df["invoice_id"].astype(str).unique().tolist())
    print("\nДоступные invoice_id:")
    for i, inv in enumerate(ids, start=1):
        print(f"{i}. {inv}")

    while True:
        raw = input("\nВведите номер из списка или invoice_id вручную: ").strip()
        if not raw:
            continue

        # если ввели номер
        if raw.isdigit():
            idx = int(raw)
            if 1 <= idx <= len(ids):
                return ids[idx - 1]
            print("Неверный номер. Попробуйте ещё раз.")
            continue

        # если ввели invoice_id
        if raw in ids:
            return raw

        print("Такого invoice_id нет в CSV. Попробуйте ещё раз.")


def main() -> None:
    ensure_dirs()

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Не найден файл данных: {CSV_PATH}")

    template_path = TEMPLATES_DIR / TEMPLATE_NAME
    if not template_path.exists():
        raise FileNotFoundError(f"Не найден шаблон: {template_path}")

    df = load_csv(CSV_PATH)
    invoice_id = choose_invoice_id(df)

    pdf_path = build_pdf(invoice_id, df)
    print(f"\nГотово: {pdf_path}")

    open_file(pdf_path)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nОшибка: {e}")
        sys.exit(1)

