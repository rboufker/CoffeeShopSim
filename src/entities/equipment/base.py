# entities/equipment/base.py
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class EquipmentSpec:
    model: str
    # arbitrary key→value spec fields loaded from JSON
    fields: Dict[str, Any] = field(default_factory=dict)

class Equipment:
    def __init__(self, spec: EquipmentSpec):
        self.spec = spec
        self.owned_upgrades: Dict[str, int] = {}

    def current(self, key: str, default=None):
        return self.spec.fields.get(key, default)

    def to_dict(self):
        return {"model": self.spec.model, "fields": self.spec.fields, "up": self.owned_upgrades}

    @classmethod
    def from_dict(cls, data):
        spec = EquipmentSpec(data["model"], data.get("fields", {}))
        obj = cls(spec)
        obj.owned_upgrades = data.get("up", {})
        return obj
