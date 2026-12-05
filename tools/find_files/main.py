from pathlib import Path
from schema import MetaData, FindFilesParameters, FindFilesResponse, SingleFile

SANDBOX_ROOT = Path(__file__).resolve().parent

RESOLVED_SANDBOX_ROOT = Path(SANDBOX_ROOT).resolve()


def resolve_workspace_path(path: str) -> Path:
    return (RESOLVED_SANDBOX_ROOT / path).resolve()


def validate_find_files_params(params: FindFilesParameters) -> None:
    resolved_path = resolve_workspace_path(path=params.path_root)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("you are not allowed to access this directory")

    if not resolved_path.exists():
        raise FileNotFoundError(f"Invalid directory path: {params.path_root}")
    if not resolved_path.is_dir():
        raise NotADirectoryError(f"Invalid path: {params.path_root}")


def find_files(params: FindFilesParameters) -> FindFilesResponse:
    validate_find_files_params(params)
    resolved_path = resolve_workspace_path(path=params.path_root)
    files: list[SingleFile] = []
    for file in sorted(resolved_path.rglob(params.pattern_str)):
        if not file.resolve().is_relative_to(RESOLVED_SANDBOX_ROOT):
            raise PermissionError("file is not in the sandbox")
        if file.is_symlink() or not file.is_file():
            continue
        files.append(
            SingleFile(
                path=str(file.relative_to(RESOLVED_SANDBOX_ROOT)),
                metadata=MetaData(
                    name=file.name,
                    size_bytes=file.stat().st_size,
                ),
            )
        )
    return FindFilesResponse(files=files, total_files=len(files))


if __name__ == "__main__":
    result = find_files(FindFilesParameters(path_root=".", pattern_str="*"))
    print(result)
