from pydantic import BaseModel, ConfigDict, Field


class MetaData(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    name: str
    size_bytes: int | None

class ListItem(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1)
    is_dir: bool
    metadata: MetaData

class ListDirectoryResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    items: list[ListItem]
    total_items: int

class ListDirectoryParameters(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    path: str = Field(min_length=1,default=".")


