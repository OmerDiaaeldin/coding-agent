from pathlib import Path
from tools.list_directory.schema import ListItem, ListDirectoryResponse, ListDirectoryParameters, MetaData
from langchain.tools import tool, ToolRuntime
from context import AgentContext


def resolve_workspace_path(path: str,sandbox_root:Path) -> Path:
    return (sandbox_root / path).resolve()


def validate_list_directory_params(params: ListDirectoryParameters, runtime: ToolRuntime[AgentContext]) -> None:
    sandbox_root = runtime.context.root_path.resolve(strict=True)
    resolved_path = resolve_workspace_path(path=params.path,sandbox_root=sandbox_root)

    if not resolved_path.is_relative_to(sandbox_root):
        raise PermissionError("you are not allowed to access this directory")

    if not resolved_path.exists():
        raise FileNotFoundError(f"Invalid directory path: {params.path}")
    if not resolved_path.is_dir():
        raise NotADirectoryError(f"Invalid path: {params.path}")


@tool
def list_directory(params: ListDirectoryParameters, runtime: ToolRuntime[AgentContext]) -> ListDirectoryResponse:
    """
    Use this to list the immediate children inside a directory
    """    
    sandbox_root = runtime.context.root_path.resolve(strict=True)
    validate_list_directory_params(params,runtime)
    resolved_path = resolve_workspace_path(path=params.path,sandbox_root=sandbox_root)
    items: list[ListItem] = []
    for item in sorted(resolved_path.iterdir(), key=lambda x: x.name):
        if item.is_symlink():
            continue
        items.append(
            ListItem(
                path=str(item.relative_to(sandbox_root)),
                is_dir=item.is_dir(),
                metadata=MetaData(
                    name=item.name,
                    size_bytes=item.stat().st_size if item.is_file() else None,
                ),
            )
        )
    return ListDirectoryResponse(items=items, total_items=len(items))

