from pathlib import Path
from pydantic import BaseModel,ConfigDict, Field, field_validator
class CreateFileParameters(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1)
    content: str = ""

    @field_validator("path")
    @classmethod
    def validate_path(cls,path: str):
        pathObj = Path(path)
        if pathObj.is_absolute():
            raise ValueError("path must not be absolute")
        if "\x00" in path:
            raise ValueError("path must not contain null characters")
        return path

    

class CreateFileResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1)
    success: bool
