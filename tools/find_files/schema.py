from pydantic import BaseModel, ConfigDict, Field, field_validator
from pathlib import Path

class MetaData(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    name: str
    size_bytes: int


class SingleFile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    path: str = Field(min_length=1)
    metadata: MetaData


class FindFilesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    files: list[SingleFile]
    total_files: int


class FindFilesParameters(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    path_root: str = Field(min_length=1, default=".")
    pattern_str: str = Field(min_length=1, default="*")

    @field_validator("pattern_str")
    @classmethod
    def validate_pattern_str(cls, pattern_str: str):
        patternObj = Path(pattern_str)
        if patternObj.is_absolute():
            raise ValueError("Pattern string must not be an absolute path")
        if ".." in patternObj.parts:
            raise ValueError("Pattenr string must not contain ..")
        if "\x00" in pattern_str:
            raise ValueError("Pattern string must not contain null bytes")
        return pattern_str
