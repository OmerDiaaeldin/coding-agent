from pydantic import BaseModel, ConfigDict, Field, model_validator
class ReadFileParameters(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )

    path:str = Field(min_length=1)
    first_line: int = Field(gt=0,default=1)
    last_line: int | None = Field(gt=0,default=None)

    @model_validator(mode="after")
    def validate_line_range(self):
        if(self.last_line and self.first_line > self.last_line):
            raise ValueError("First line must be less than or equal to last line")
        return self
class FileLine(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    line_number: int
    content: str

class ReadFileResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )
    returned_lines: int
    lines: list[FileLine]
    total_lines: int
    path:str
