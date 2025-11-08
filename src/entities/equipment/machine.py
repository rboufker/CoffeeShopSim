# entities/machine.py
import json, os
from dataclasses import dataclass
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(__file__), "../../data")

def load_json(filename: str) -> Dict[str, Any]:
    with open(os.path.join(DATA_DIR, filename), "r") as f:
        return json.load(f)

MACHINE_DATA = load_json("machines.json")
UPGRADE_DATA = load_json("upgrades.json")  # <- structure: { "machine": { upgrade_name: {...} }, ... }

@dataclass
class MachineSpec:
    model: str
    group_heads: int
    steam_wands: int
    auto_dose: bool
    auto_tamp: bool
    temp_stability: float
    shot_flow_rate: float
    steam_power: float
    recovery_speed: float
    grind_assist: float
    ui_hints: bool

class Machine:
    def __init__(self, model: str = "Wood Machine I"):
        data = MACHINE_DATA.get(model, MACHINE_DATA["Wood Machine I"])
        self.spec = MachineSpec(model=model, **data)
        self.model = self.spec.model           
        self.owned_upgrades: Dict[str, int] = {}

    # ---------- Gameplay modifiers ----------
    def grind_rate_mul(self) -> float:   return self.spec.grind_assist
    def steam_rate_mul(self) -> float:   return self.spec.steam_power
    def temp_stability_mul(self) -> float: return self.spec.temp_stability
    def concurrent_shots(self) -> int:   return self.spec.group_heads
    def concurrent_steam(self) -> int:   return self.spec.steam_wands

    def shot_time_seconds(self, target_ml: float = 36.0) -> float:
        base = 28.0 * (target_ml / 36.0)
        return max(8.0, base / self.spec.shot_flow_rate)

    # Optional param tweakers (you can keep these for now)
    def adjust_steam_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        p = params.copy()
        p["TEMP_RISE"]   = p.get("TEMP_RISE", 12.0) * self.spec.steam_power
        p["BUBBLE_POP_K"] = p.get("BUBBLE_POP_K", 0.25) * (0.95 + 0.05 * self.spec.temp_stability)
        return p

    def adjust_grind_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        p = params.copy()
        p["base_rate"]  = p.get("base_rate", 7.5) * self.spec.grind_assist
        p["tail_slow"]  = min(0.9, p.get("tail_slow", 0.6) + (self.spec.grind_assist - 1.0) * 0.2)
        return p

    def has_auto_dose(self) -> bool: return self.spec.auto_dose
    def has_auto_tamp(self) -> bool: return self.spec.auto_tamp

    # ---------- Shop / upgrades (generic: set/add/multiplier) ----------
    def _catalog(self) -> Dict[str, Any]:
        return UPGRADE_DATA.get("machine", {})   # upgrades specific to machine

    def can_buy(self, upgrade: str, money: float) -> bool:
        cat = self._catalog()
        if upgrade not in cat:
            return False
        max_levels = cat[upgrade].get("max", 1)
        if self.owned_upgrades.get(upgrade, 0) >= max_levels:
            return False
        return money >= self.current_cost(upgrade)

    def current_cost(self, upgrade: str) -> int:
        cat = self._catalog()
        base = cat[upgrade]["cost"]
        level = self.owned_upgrades.get(upgrade, 0)
        return int(round(base * (1.2 ** level)))  # simple scaling

    def buy(self, upgrade: str, money: float) -> float:
        if not self.can_buy(upgrade, money):
            return money
        cost = self.current_cost(upgrade)
        self._apply_upgrade(upgrade)
        self.owned_upgrades[upgrade] = self.owned_upgrades.get(upgrade, 0) + 1
        return money - cost

    def _apply_upgrade(self, upgrade: str) -> None:
        """Generic field modifier based on upgrades.json."""
        cfg = self._catalog()[upgrade]
        field = cfg["field"]
        # current value on spec
        cur = getattr(self.spec, field)

        if "set" in cfg:
            new_val = cfg["set"]
        else:
            new_val = cur
            if "add" in cfg:
                new_val = new_val + cfg["add"]
            if "multiplier" in cfg:
                new_val = new_val * cfg["multiplier"]

        # clamp simple integer fields if needed
        if field in ("group_heads", "steam_wands"):
            new_val = int(new_val)
            if field == "steam_wands":
                new_val = min(2, new_val)

        setattr(self.spec, field, new_val)

    # ---------- Persistence ----------
    def to_dict(self) -> Dict[str, Any]:
        return {
            "model": self.model,
            "spec": self.spec.__dict__.copy(),
            "owned_upgrades": self.owned_upgrades.copy(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Machine":
        m = cls(data.get("model", "StarterOne"))
        # allow restoring exact spec fields if saved
        spec_dict = data.get("spec")
        if spec_dict:
            m.spec = MachineSpec(**spec_dict)
        m.owned_upgrades = data.get("owned_upgrades", {})
        return m
