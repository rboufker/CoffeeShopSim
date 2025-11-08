import json, os
from entities.equipment.base import EquipmentSpec

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

def load_spec(filename: str, model: str) -> EquipmentSpec:
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r") as f:
        data = json.load(f)
    fields = data.get(model)
    if not fields:
        # fallback to first entry
        model, fields = next(iter(data.items()))
    return EquipmentSpec(model=model, fields=fields)