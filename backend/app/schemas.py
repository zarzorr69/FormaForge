from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class Verification(str, Enum):
    verified = "Verified"
    documented = "Documented"
    experimental = "Experimental"
    conflicting = "Conflicting"
    outdated = "Outdated"
    unknown = "Unknown"


class Compatibility(BaseModel):
    equipment_types: list[str] = []
    equipment_ids: list[str] = []
    excludes: list[str] = []
    evidence: list[str] = []
    resolved: bool = False


class ModDetails(BaseModel):
    max_rank: int | None = Field(None, ge=0)
    base_drain: int | None = None
    polarity: str | None = None
    rarity: str | None = None
    ranks: list[dict] = []
    compatibility: Compatibility = Compatibility()
    categories: list[str] = []
    effects: list[dict] = []
    set_bonus: dict | None = None
    activation: dict | None = None
    max_stacks: int | None = None
    duration: float | None = None
    acquisition: list[dict] = []


class Normalized(BaseModel):
    model_config = ConfigDict(extra="allow")
    source_key: str = Field(min_length=1)
    name: str = Field(min_length=1)
    category: str
    description: str = ""
    stats: dict = {}
    attacks: list[dict] = []
    traits: list = []
    restrictions: dict = {}
    relationships: list[dict] = []
    mod: ModDetails | None = None
    artwork: dict = {}
    patch_history: list = []
    extras: dict = {}


class RuleSpec(BaseModel):
    id: str
    version: int = Field(ge=1)
    equipment: list[str]
    game_versions: list[str]
    sources: list[str]
    implementation_id: str | None = None
    formula_description: str | None = None
    exceptions: list[str] = []
    verification: Verification = Verification.unknown
    regression_tests: list[str] = []
