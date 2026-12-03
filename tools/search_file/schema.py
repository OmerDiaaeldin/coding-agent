
from pydantic import BaseModel, ConfigDict, Field, field_validator
class Submatch(BaseModel):
    text: str
    start_byte: int
    end_byte: int


class SearchLine(BaseModel):
    line_number: int
    content: str
    is_match: bool
    submatches: list[Submatch]


class FileSearchResult(BaseModel):
    path: str
    matched_lines: int
    lines: list[SearchLine]


class SearchResponse(BaseModel):
    success: bool
    matched_lines: int
    total_matches: int
    files: list[FileSearchResult]
    truncated: bool = False
    error: str | None = None

class SearchParameters(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_default=True
    )

    directory: str = "."
    pattern_str: str = Field(
        min_length=1,
        max_length=10000
    )
    regex: bool = False
    ignore_case: bool = False
    extensions: list[str] | None = None
    before: int = Field(ge=0, le=100,default=0)
    after: int = Field(ge=0, le=100, default=0)
    max_matches_per_file: int = Field(gt = 0, le=100, default=50)
    timeout: float = Field(gt=0,le=300,default=10,allow_inf_nan=False)

    @field_validator("pattern_str")
    @classmethod
    def validate_pattern_str(cls,pattern_str):
        if "\x00" in pattern_str:
                raise ValueError(
                    "pattern must contain no NUL characters"
                )
        return pattern_str

    @field_validator("extensions")
    @classmethod
    def validate_extensions(cls,extensions: list[str] | None):
        if extensions is None:
            return None
        normalized_extensions = set()
        for ext in extensions:
            ext = ext.removeprefix(".")
            for part in ext.split("."):
                if not part or not all((c.isascii() and (c.isalnum() or c in "+-_") ) for c in part):
                    raise ValueError(
                        f"Invalid extension '{ext}'"
                    )
            normalized_extensions.add(f".{ext}")
        return sorted(normalized_extensions)

