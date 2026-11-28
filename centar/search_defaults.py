"""Route-search defaults (search_defaults.json) plus small shared helpers."""

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

DEFAULTS_FILE = Path(__file__).with_name("search_defaults.json")


@dataclass(frozen=True)
class SearchDefaults:
    search_algorithm: Literal["dijkstra", "astar"]
    replan_interval: float
    traffic_light_penalty: float | None
    astar_heuristic_weight: float


def is_number(value: object, minimum: float = -math.inf, *, strict: bool = False) -> bool:
    """True for a finite int/float >= minimum (> minimum when strict); bools are rejected."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and (value > minimum if strict else value >= minimum)
    )


def _number_type(minimum: float, strict: bool, message: str):
    def parse(text: str) -> float:
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"invalid number: {text!r}") from None
        if not is_number(value, minimum, strict=strict):
            raise argparse.ArgumentTypeError(f"must be {message} (got {text})")
        return value
    return parse


# argparse `type=` helpers, shared by every command-line script.
positive_float = _number_type(0, True, "a finite number greater than zero")
non_negative_float = _number_type(0, False, "a finite number, zero or greater")
finite_float = _number_type(-math.inf, False, "a finite number")


def write_json_atomic(path: Path, data: object) -> None:
    """Write JSON through a temporary file so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(path)


def load_search_defaults(path: Path = DEFAULTS_FILE) -> SearchDefaults:
    values = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(values, dict):
        raise ValueError(f"Search defaults in {path} must be a JSON object.")

    algorithm = values.get("search_algorithm")
    if algorithm not in ("dijkstra", "astar"):
        raise ValueError(
            f"Invalid search_algorithm in {path}: expected 'dijkstra' or 'astar'."
        )

    def number(key: str, strict: bool = False) -> float:
        if not is_number(values.get(key), 0, strict=strict):
            raise ValueError(f"Invalid {key} in {path}.")
        return float(values[key])

    return SearchDefaults(
        search_algorithm=algorithm,
        replan_interval=number("replan_interval", strict=True),
        # null means "automatic": 0 s with signal priority, otherwise 15 s.
        traffic_light_penalty=(
            None if values.get("traffic_light_penalty") is None
            else number("traffic_light_penalty")
        ),
        astar_heuristic_weight=number("astar_heuristic_weight"),
    )


def save_search_defaults(defaults: SearchDefaults, path: Path = DEFAULTS_FILE) -> None:
    write_json_atomic(path, asdict(defaults))
