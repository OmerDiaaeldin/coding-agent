from pydantic import BaseModel, ConfigDict, Field, field_validator
class EditFileParameters(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1)
    old_text: str = Field(min_length=1)
    new_text: str

    @field_validator("path")
    @classmethod
    def validate_path(cls,path):
        pathObj = Path(path)
        if pathObj.is_absolute():
            raise ValueError("the path should not be absolute")
        if "\x00" in path:
            raise ValueError("path must not contain null characters")
        return path
        
class EditFileResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1)
    success: bool
