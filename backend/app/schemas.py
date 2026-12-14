from enum import Enum
from datetime import date
from pydantic import BaseModel, Field, model_validator

FOREST_BLOCKS = [
    "Eastern Mau", "South West Mau", "Transmara",
    "Maasai Mau", "Western Mau", "Southern Mau",
]


class AreaType(str, Enum):
    entire_mau = "entire_mau"
    block = "block"


class ModelChoice(str, Enum):
    random_forest = "random_forest"
    xgboost = "xgboost"


class DateRange(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def _check(self):
        if self.end < self.start:
            raise ValueError("end must be on or after start")
        return self


class MonitorRequest(BaseModel):
    area_type: AreaType
    block: str | None = Field(default=None, description="Required when area_type=block")
    previous_month: DateRange
    current_month: DateRange
    model_choice: ModelChoice = ModelChoice.random_forest

    @model_validator(mode="after")
    def _check_block(self):
        if self.area_type == AreaType.block:
            if not self.block:
                raise ValueError("block is required when area_type=block")
            if self.block not in FOREST_BLOCKS:
                raise ValueError(f"block must be one of {FOREST_BLOCKS}")
        return self


class WarningLevel(str, Enum):
    green = "green"
    yellow = "yellow"
    orange = "orange"
    red = "red"


class MonitorResult(BaseModel):
    area_label: str
    previous_carbon: float          # t C/ha
    current_carbon: float           # t C/ha
    carbon_change: float            # t C/ha
    percentage_change: float
    status: str                     # Gain | Stable | Loss
    warning: WarningLevel
    recommended_action: str
    message: str
    map_tile_url: str | None = None
    bounds: list[list[float]] | None = None  # [[south, west], [north, east]] for map fit
    demo: bool = False


class Thresholds(BaseModel):
    stable_band_pct: float = Field(gt=0)
    moderate_loss_pct: float = Field(gt=0)
    severe_loss_pct: float = Field(gt=0)
    actions: dict[str, str]

    @model_validator(mode="after")
    def _check(self):
        if not (self.stable_band_pct < self.moderate_loss_pct < self.severe_loss_pct):
            raise ValueError("Require stable_band_pct < moderate_loss_pct < severe_loss_pct.")
        required = {"green", "yellow", "orange", "red"}
        missing = required - set(self.actions)
        if missing:
            raise ValueError(f"actions must include: {sorted(required)} (missing {sorted(missing)})")
        if any(not str(v).strip() for v in self.actions.values()):
            raise ValueError("action text cannot be empty")
        return self


class JobStatus(str, Enum):
    pending = "pending"
    running = "running"
    done = "done"
    error = "error"


class Job(BaseModel):
    id: str
    status: JobStatus
    stage: str = ""                 # human-readable progress, e.g. "fetching Sentinel-2"
    result: MonitorResult | None = None
    error: str | None = None
