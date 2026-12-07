from pathlib import Path
from tools.read_file.schema import ReadFileParameters, FileLine, ReadFileResponse
from langchain.tools import tool, ToolRuntime
from context import AgentContext

def resolve_workspace_path(path: str, sandbox_root: Path) -> Path:
    return (sandbox_root / path).resolve()


def validate_read_file_params(params: ReadFileParameters, runtime: ToolRuntime[AgentContext]) -> None:
    sandbox_root = runtime.context.root_path
    resolved_path = resolve_workspace_path(path=params.path,sandbox_root=sandbox_root)

    if not resolved_path.is_relative_to(sandbox_root):
        raise PermissionError("you are not allowed to access this file")

    if not (resolved_path.exists() and resolved_path.is_file()):
        raise ValueError(f"Invalid file path: {params.path}")


@tool
def read_file(params: ReadFileParameters, runtime: ToolRuntime[AgentContext]) -> ReadFileResponse:
    """
    use this function to read the contents of a file from line to line
    """
    sandbox_root = runtime.context.root_path
    validate_read_file_params(params,runtime)

    resolved_path = resolve_workspace_path(params.path,sandbox_root)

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
            path=str(resolved_path.relative_to(sandbox_root)),
        )
    return file_read_results


