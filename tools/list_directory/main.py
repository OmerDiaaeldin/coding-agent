from pathlib import Path
from schema import ListItem, ListDirectoryResponse, ListDirectoryParameters, MetaData

SANDBOX_ROOT = Path(__file__).resolve().parent
RESOLVED_SANDBOX_ROOT = Path(SANDBOX_ROOT).resolve()


def resolve_workspace_path(path: str) -> Path:
    return (RESOLVED_SANDBOX_ROOT / path).resolve()


def validate_list_directory_params(params: ListDirectoryParameters) -> None:
    resolved_path = resolve_workspace_path(path=params.path)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("you are not allowed to access this directory")

    if not resolved_path.exists():
        raise FileNotFoundError(f"Invalid directory path: {params.path}")
    if not resolved_path.is_dir():
        raise NotADirectoryError(f"Invalid path: {params.path}")


def list_directory(params: ListDirectoryParameters) -> ListDirectoryResponse:
    validate_list_directory_params(params)
    resolved_path = resolve_workspace_path(path=params.path)
    items: list[ListItem] = []
    for item in sorted(resolved_path.iterdir(), key=lambda x: x.name):
        if item.is_symlink():
            continue
        items.append(
            ListItem(
                path=str(item.relative_to(RESOLVED_SANDBOX_ROOT)),
                is_dir=item.is_dir(),
                metadata=MetaData(
                    name=item.name,
                    size_bytes=item.stat().st_size if item.is_file() else None,
                ),
            )
        )
    return ListDirectoryResponse(items=items, total_items=len(items))


if __name__ == "__main__":
    result = list_directory(ListDirectoryParameters(path="."))
    print(result)
