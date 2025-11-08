# entities/loadout.py
from entities.equipment.machine import Machine
from entities.equipment.grinder import Grinder
from entities.equipment.tamper import Tamper
from entities.equipment.steamer import Steamer

class Loadout:
    def __init__(self, machine: Machine, grinder: Grinder, tamper: Tamper, steamer: Steamer):
        self.machine = machine
        self.grinder = grinder
        self.tamper = tamper
        self.steamer = steamer

    def to_dict(self):
        return {
            "machine": self.machine.to_dict(),
            "grinder": self.grinder.to_dict(),
            "tamper": self.tamper.to_dict(),
            "steamer": self.steamer.to_dict(),
        }