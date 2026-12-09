"""Convert raw form values into validated calculator inputs."""

from calculators import CalculatorError
from toolkit.units import parse_float, parse_int, parse_list, to_base


def is_field_visible(field, choices):
    """Evaluate a field's optional visible_if rule against current choices."""
    if not field.visible_if:
        return True
    for dependency, expected in field.visible_if.items():
        current = choices.get(dependency, "")
        if isinstance(expected, (tuple, list, set)):
            if current not in expected:
                return False
        elif current != expected:
            return False
    return True


def _selected_unit(field, units):
    if not field.units:
        return ""
    unit = units.get(field.key, field.default_unit or field.units[0])
    if unit not in field.units:
        raise CalculatorError(f"Choose a valid unit for {field.label}.")
    return unit


def _display(raw, unit=""):
    raw = raw.strip()
    return f"{raw} {unit}".strip()


def collect_tool_inputs(tool, raw_values, units=None, choices=None):
    """Validate a tool form and return SI inputs plus human-readable inputs.

    raw_values: text entered in number/int/text/list boxes.
    units: selected unit for each unit-bearing field.
    choices: selected strings for choice/color menus.
    """
    units = units or {}
    choices = choices or {}

    defaults = {
        field.key: field.default
        for field in tool.fields
        if field.kind in ("choice", "color")
    }
    effective_choices = dict(defaults)
    effective_choices.update(choices)

    inputs = {}
    display_inputs = {}

    for field in tool.fields:
        if not is_field_visible(field, effective_choices):
            continue

        selected = effective_choices.get(field.key, field.default)
        raw = str(raw_values[field.key]) if field.key in raw_values else str(field.default)

        if field.kind in ("choice", "color"):
            if not selected and field.required:
                raise CalculatorError(f"{field.label} is required.")
            if not selected:
                continue
            inputs[field.key] = selected
            display_inputs[field.label] = selected
            continue

        if field.kind == "int":
            if not raw.strip() and not field.required:
                continue
            value = parse_int(raw, field.label)
            inputs[field.key] = value
            display_inputs[field.label] = str(value)
            continue

        if field.kind == "text":
            value = raw.strip()
            if not value:
                if field.required:
                    raise CalculatorError(f"{field.label} is required.")
                continue
            inputs[field.key] = value
            display_inputs[field.label] = value
            continue

        if field.kind == "number":
            if not raw.strip():
                if field.required:
                    raise CalculatorError(f"{field.label} is required.")
                continue
            unit = _selected_unit(field, units)
            value = parse_float(raw, field.label, allow_negative=True)
            if tool.key != "unit_converter" and unit:
                value = to_base(value, unit)
            inputs[field.key] = value
            display_inputs[field.label] = _display(raw, unit)
            continue

        if field.kind == "list":
            if not raw.strip():
                if field.required:
                    raise CalculatorError(f"{field.label} is required.")
                continue
            unit = _selected_unit(field, units)
            values = parse_list(raw, field.label, allow_negative=True)
            if unit:
                values = [to_base(value, unit) for value in values]
            inputs[field.key] = values
            display_inputs[field.label] = _display(raw, unit)
            continue

        raise CalculatorError(f"Unsupported input type: {field.kind}")

    return inputs, display_inputs


__all__ = ["collect_tool_inputs", "is_field_visible"]
