"""Практика: перевод между форматами CSV, JSON, YAML."""

import json


def csv_to_records(text: str) -> list[dict]:
    lines = text.splitlines()
    lines = [line for line in lines if line.strip() != ""]
    if not lines:
        return []

    header = [h.strip() for h in lines[0].split(",")]
    
    records = []
    for line in lines[1:]:
        values = [v.strip() for v in line.split(",")]
        records.append(dict(zip(header, values)))
    return records


def _parse_scalar(value: str):
    value = value.strip()
    if value == "":
        return ""
    lowered = value.lower()
    if lowered in ("true", "yes"):
        return True
    if lowered in ("false", "no"):
        return False
    
    value_for_number = value.replace(",", ".")
    
    try:
        return int(value_for_number)
    except ValueError:
        pass
    try:
        return float(value_for_number)
    except ValueError:
        pass
    return value


def parse_settings(lines: list[str]) -> dict:
    result: dict = {}
    current_list_key = None

    for raw_line in lines:
        line = raw_line.split("#", 1)[0]
        if line.strip() == "":
            continue

        stripped = line.strip()

        if stripped.startswith("- "):
            item = stripped[2:].strip()
            if current_list_key is not None:
                result[current_list_key].append(_parse_scalar(item))
            continue
        elif stripped == "-":
            if current_list_key is not None:
                result[current_list_key].append("")
            continue

        if ":" in stripped:
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()

            if value == "":
                result[key] = []
                current_list_key = key
            else:
                result[key] = _parse_scalar(value)
                current_list_key = None

    return result


def merge_by_key(rows: list[dict], extra: dict, key: str = "id") -> list[dict]:
    merged = []
    for row in rows:
        new_row = dict(row)
        row_key = str(row.get(key))
        if row_key in extra:
            for field, value in extra[row_key].items():
                if field not in new_row:
                    new_row[field] = value
        merged.append(new_row)
    return merged


def records_to_json(records: list[dict]) -> str:
    return json.dumps(records, ensure_ascii=False, indent=2, sort_keys=True)
