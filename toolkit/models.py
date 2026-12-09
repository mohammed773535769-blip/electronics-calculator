"""Shared data structures for tools, fields, and calculation output."""

from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True)
class FieldSpec:
    """Description of one input field in a calculator page."""

    key: str
    label: str
    kind: str = "number"
    units: tuple[str, ...] = ()
    default_unit: str = ""
    placeholder: str = ""
    choices: tuple[str, ...] = ()
    default: str = ""
    required: bool = True
    hint: str = ""
    visible_if: dict[str, str] | None = None
    full_width: bool = False


@dataclass
class CalcResult:
    """Formatted calculation result plus the engineering audit trail."""

    summary: str
    values: dict
    rows: list[tuple[str, str]]
    steps: list[str] = field(default_factory=list)
    assumptions: str = ""


@dataclass(frozen=True)
class ToolSpec:
    """A calculator or reference page in the toolkit."""

    key: str
    title: str
    category: str
    description: str
    formula: str
    icon: str
    fields: tuple[FieldSpec, ...] = ()
    calculate: Callable[[dict, dict], CalcResult] | None = None
    visual: str = ""
    keywords: tuple[str, ...] = ()
    kind: str = "calculator"
    reference_key: str = ""


def field(
    key,
    label,
    kind="number",
    units=(),
    default_unit="",
    placeholder="",
    choices=(),
    default="",
    required=True,
    hint="",
    visible_if=None,
    full_width=False,
):
    """Small helper for readable tool definitions."""
    return FieldSpec(
        key=key,
        label=label,
        kind=kind,
        units=units,
        default_unit=default_unit,
        placeholder=placeholder,
        choices=choices,
        default=default,
        required=required,
        hint=hint,
        visible_if=visible_if,
        full_width=full_width,
    )
