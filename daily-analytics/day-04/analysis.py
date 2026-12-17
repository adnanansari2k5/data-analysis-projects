"""Analyse a deterministic, synthetic employee attrition dataset."""
from __future__ import annotations
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load_rows(path: Path = ROOT / "employees.csv") -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    required = {"employee_id", "department", "overtime", "monthly_income",
                "years_at_company", "satisfaction", "attrition"}
    if not rows or set(rows[0]) != required:
        raise ValueError("Unexpected or empty dataset")
    if len({row["employee_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate employee IDs")
    if any(row["attrition"] not in {"Yes", "No"} for row in rows):
        raise ValueError("Invalid attrition label")
    return rows

def summarise(rows: list[dict[str, str]], key: str) -> list[dict[str, object]]:
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row)
    result = []
    for group, members in sorted(groups.items()):
        leavers = sum(row["attrition"] == "Yes" for row in members)
        result.append({
            key: group,
            "employees": len(members),
            "attrition_count": leavers,
            "attrition_rate_pct": round(100 * leavers / len(members), 2),
        })
    return result

def write_csv(rows: list[dict[str, object]], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def write_svg(rows: list[dict[str, object]], path: Path) -> None:
    width, height = 760, 110 + 70 * len(rows)
    bars = []
    for index, row in enumerate(rows):
        y = 75 + index * 70
        value = float(row["attrition_rate_pct"])
        bar_width = value * 5
        bars.append(
            f'<text x="20" y="{y+21}" font-size="16">{row["overtime"]}</text>'
            f'<rect x="115" y="{y}" width="{bar_width:.1f}" height="28" rx="5" fill="#e05260"/>'
            f'<text x="{125+bar_width:.1f}" y="{y+20}" font-size="15">{value:.2f}%</text>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="#fff"/>'
        '<text x="20" y="35" font-size="23" font-weight="bold">Synthetic attrition by overtime</text>'
        '<text x="20" y="58" font-size="13" fill="#555">600 fictional employees · deterministic sample</text>'
        + "".join(bars) + "</svg>"
    )
    path.write_text(svg, encoding="utf-8")

def main() -> None:
    rows = load_rows()
    by_department = summarise(rows, "department")
    by_overtime = summarise(rows, "overtime")
    write_csv(by_department, ROOT / "summary_by_department.csv")
    write_csv(by_overtime, ROOT / "summary_by_overtime.csv")
    write_svg(by_overtime, ROOT / "attrition_by_overtime.svg")
    leavers = sum(row["attrition"] == "Yes" for row in rows)
    print(f"Employees: {len(rows)}")
    print(f"Attrition: {leavers}/{len(rows)} ({100*leavers/len(rows):.2f}%)")
    for row in by_overtime:
        print(f"Overtime={row['overtime']}: {row['attrition_rate_pct']:.2f}%")

if __name__ == "__main__":
    main()
