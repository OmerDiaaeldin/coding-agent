from pathlib import Path
from schema import ReadFileParameters, FileLine, ReadFileResponse

SANDBOX_ROOT = Path(__file__).resolve().parent
RESOLVED_SANDBOX_ROOT = Path(SANDBOX_ROOT).resolve()


def resolve_workspace_path(path: str) -> Path:
    return (RESOLVED_SANDBOX_ROOT / path).resolve()


def validate_read_file_params(params: ReadFileParameters) -> None:
    resolved_path = resolve_workspace_path(path=params.path)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("you are not allowed to access this file")

    if not (resolved_path.exists() and resolved_path.is_file()):
        raise ValueError(f"Invalid file path: {params.path}")


def read_file(params: ReadFileParameters) -> ReadFileResponse:
    validate_read_file_params(params)

    resolved_path = resolve_workspace_path(params.path)

    with resolved_path.open("r", encoding="utf-8") as file:
        all_lines = file.readlines()

        selected_lines = all_lines[params.first_line - 1 : params.last_line]
        file_read_results = ReadFileResponse(
            returned_lines=len(selected_lines),
            lines=[
                FileLine(
                    line_number=i,
                    content=line.rstrip("\r\n"),
                )
                for i, line in enumerate(selected_lines, start=params.first_line)
            ],
            total_lines=len(all_lines),
            path=str(resolved_path.relative_to(RESOLVED_SANDBOX_ROOT)),
        )
    return file_read_results


if __name__ == "__main__":
    params = ReadFileParameters(
        path="search_data/logs/application.log", first_line=3, last_line=None
    )
    file_read_results = read_file(params)
    print(file_read_results.returned_lines)
    for line in file_read_results.lines:
        print(line.content)
