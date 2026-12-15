from enum import Enum
from datetime import date, datetime, timezone
from pydantic import BaseModel, Field, model_validator

FOREST_BLOCKS = [
    "Eastern Mau", "South West Mau", "Transmara",
    "Maasai Mau", "Western Mau", "Southern Mau",
]
SENTINEL_START = date(2017, 3, 28)
MAX_PERIOD_DAYS = 31


class AreaType(str, Enum):
    entire_mau = "entire_mau"
    block = "block"


class ModelChoice(str, Enum):
    xgboost = "xgboost"


class DateRange(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def _check(self):
        if self.end < self.start:
            raise ValueError("end must be on or after start")
        if self.start < SENTINEL_START:
            raise ValueError("start must be on or after 2017-03-28 for this Sentinel-2 collection")
        if self.end > datetime.now(timezone.utc).date():
            raise ValueError("end must not be in the future")
        if (self.end - self.start).days >= MAX_PERIOD_DAYS:
            raise ValueError(f"each period may span at most {MAX_PERIOD_DAYS} days")
        return self


class MonitorRequest(BaseModel):
    area_type: AreaType
    block: str | None = Field(default=None, description="Required when area_type=block")
    previous_month: DateRange
    current_month: DateRange
    model_choice: ModelChoice = ModelChoice.xgboost

    @model_validator(mode="after")
    def _check_request(self):
        if self.previous_month.end >= self.current_month.start:
            raise ValueError("the previous period must end before the current period starts")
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


class ComparisonCoverage(BaseModel):
    previous_scenes: int
    current_scenes: int
    paired_pixels: int
    target_pixels: int
    sampling_scale_m: int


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
    map_method: str | None = None
    bounds: list[list[float]] | None = None  # [[south, west], [north, east]] for map fit
    demo: bool = False
    previous_period: DateRange | None = None
    current_period: DateRange | None = None
    coverage: ComparisonCoverage | None = None


class Thresholds(BaseModel):
    stable_band_pct: float = Field(gt=0, le=100)
    moderate_loss_pct: float = Field(gt=0, le=100)
    severe_loss_pct: float = Field(gt=0, le=100)
    actions: dict[str, str]

    @model_validator(mode="after")
    def _check(self):
        if not (self.stable_band_pct < self.moderate_loss_pct < self.severe_loss_pct):
            raise ValueError("Require stable_band_pct < moderate_loss_pct < severe_loss_pct.")
        required = {"green", "yellow", "orange", "red"}
        missing = required - set(self.actions)
        if missing:
            raise ValueError(f"actions must include: {sorted(required)} (missing {sorted(missing)})")
        if any(not 1 <= len(value.strip()) <= 400 for value in self.actions.values()):
            raise ValueError("action text must contain 1 to 400 characters")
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
