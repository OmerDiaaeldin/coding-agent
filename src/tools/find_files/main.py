from pathlib import Path
from tools.find_files.schema import MetaData, FindFilesParameters, FindFilesResponse, SingleFile
from langchain.tools import tool, ToolRuntime
from context import AgentContext

def resolve_workspace_path(path: str,sandbox_root: Path) -> Path:
    return (sandbox_root / path).resolve()


def validate_find_files_params(params: FindFilesParameters, runtime: ToolRuntime[AgentContext]) -> None:
    sandbox_root = runtime.context.root_path.resolve(strict=True)
    resolved_path = resolve_workspace_path(path=params.path_root,sandbox_root=sandbox_root)

    if not resolved_path.is_relative_to(sandbox_root):
        raise PermissionError("you are not allowed to access this directory")

    if not resolved_path.exists():
        raise FileNotFoundError(f"Invalid directory path: {params.path_root}")
    if not resolved_path.is_dir():
        raise NotADirectoryError(f"Invalid path: {params.path_root}")


@tool
def find_files(params: FindFilesParameters, runtime: ToolRuntime[AgentContext]) -> FindFilesResponse:
    """
    use this to find all files whose name match a pattern
    """
    sandbox_root = runtime.context.root_path.resolve(strict=True)
    validate_find_files_params(params,runtime)
    resolved_path = resolve_workspace_path(path=params.path_root,sandbox_root=sandbox_root)
    files: list[SingleFile] = []
    for file in sorted(resolved_path.rglob(params.pattern_str)):
        if not file.resolve().is_relative_to(sandbox_root):
            raise PermissionError(f"file is not in the sandbox: {file}")
        if file.is_symlink() or not file.is_file():
            continue
        files.append(
            SingleFile(
                path=str(file.relative_to(sandbox_root)),
                metadata=MetaData(
                    name=file.name,
                    size_bytes=file.stat().st_size,
                ),
            )
        )
    return FindFilesResponse(files=files, total_files=len(files))


