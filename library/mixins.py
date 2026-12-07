"""Simple mixins for domain entities."""

import json
from dataclasses import asdict
from typing import Any


class JsonSerializableMixin:
    """Adds dictionary and JSON serialization to dataclasses."""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), default=str, ensure_ascii=False, indent=2)
