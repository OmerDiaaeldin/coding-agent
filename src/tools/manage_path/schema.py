from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field


class ManagePathOptionsBase(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    path: str = Field(min_length=1)


class ManagePathOptionCreate(ManagePathOptionsBase):
    option: Literal["create"] = "create"
    create_parents: bool = False


class ManagePathOptionDelete(ManagePathOptionsBase):
    option: Literal["delete"] = "delete"
    recursive: bool = False


class ManagePathOptionMove(ManagePathOptionsBase):  # file only
    option: Literal["move"] = "move"
    destination: str = Field(min_length=1)


class ManagePathOptionCopy(ManagePathOptionsBase):
    option: Literal["copy"] = "copy"
    destination: str = Field(min_length=1)


ManagePathParameters = Annotated[
    ManagePathOptionCreate
    | ManagePathOptionDelete
    | ManagePathOptionMove
    | ManagePathOptionCopy,
    Field(discriminator="option"),
]


class ManagePathResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_default=True)
    option: Literal["create", "delete", "move", "copy"]
    path: str
    destination: str | None = None
    success: bool
