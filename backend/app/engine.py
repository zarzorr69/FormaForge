"""Contracts only: extracted prose is never executable code."""

from typing import Protocol
from pydantic import BaseModel

DOMAINS = (
    "base_damage elemental_damage physical_composition critical_chance critical_tiers critical_damage multishot status_chance proc_weighting damage_over_time faction_multipliers headshots armor_mitigation armor_stripping vulnerability conditional_damage gun_condition_overload melee_combo heavy_attacks tennokai attack_speed charge beam ability_scaling energy_economy survivability damage_attenuation arcane_activation weapon_exceptions incarnon companion_interactions loadout_synergies"
).split()
OBJECTIVES = (
    "cold_start first_shot first_kill fully_stacked sustained_dps burst_dps time_to_kill ramp_up status_frequency dot crowd_clearing survivability energy_sustainability ability_coverage minimum_forma shared_polarities"
).split()


class CalculationResult(BaseModel):
    status: str = "unsupported"
    value: float | None = None
    reason: str = "No validated implementation is registered."
    sources: list[str] = []
    assumptions: list[str] = []


class CalculationModule(Protocol):
    def calculate(self, context: dict) -> CalculationResult: ...


class OptimizationRequest(BaseModel):
    objective: str
    equipment_ids: list[str]
    owned_mods: list[str] | None = None
    budget: dict = {}
    constraints: dict = {}
    scenario: dict = {}  # faction, Steel Path, endurance, boss, stacking state


class Recommendation(BaseModel):
    mod_id: str
    improves: list[str]
    sacrifices: list[str]
    conditions: list[str]
    evidence: list[str]
    buckets: (
        dict  # additive, independent multipliers, separate instances, effective DPS
    )
