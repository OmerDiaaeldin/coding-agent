from pathlib import Path
import shutil
from langchain.tools import tool, ToolRuntime
from context import AgentContext
from tools.manage_path.schema import (
    ManagePathOptionCopy,
    ManagePathOptionCreate,
    ManagePathResponse,
    ManagePathParameters,
    ManagePathOptionDelete,
    ManagePathOptionMove,
)

def resolve_workspace_path(value: str, sandbox_root: Path) -> Path:
    if "\x00" in value:
        raise ValueError("Path must not contain NUL characters")

    sandbox_root = sandbox_root.resolve()
    requested_path = sandbox_root / value

    if not requested_path.is_relative_to(sandbox_root):
        raise PermissionError("Path is outside the workspace")

    relative_path = requested_path.relative_to(sandbox_root)

    if ".." in relative_path.parts:
        raise PermissionError("Parent directory traversal is not allowed")

    current_path = sandbox_root

    for part in relative_path.parts:
        current_path = current_path / part

        if current_path.is_symlink():
            raise PermissionError("Symbolic links are not supported")

    resolved_path = requested_path.resolve(strict=False)

    if not resolved_path.is_relative_to(sandbox_root):
        raise PermissionError("Path is outside the workspace")

    if resolved_path == sandbox_root:
        raise PermissionError("Cannot act on the workspace root")

    return resolved_path


def relative_path(path: Path, sandbox_root: Path) -> str:
    return str(path.relative_to(sandbox_root))


def validate_source(path: Path) -> None:
    if path.is_symlink():
        raise PermissionError("Symbolic links are not supported")

    if not path.exists():
        raise FileNotFoundError("The path does not exist")

    if not (path.is_file() or path.is_dir()):
        raise ValueError("Path is not a regular file or directory")


def validate_directory_tree(path: Path, sandbox_root: Path) -> None:
    for item in path.iterdir():

        if item.is_symlink():
            raise PermissionError(f"Symbolic link found: {relative_path(item, sandbox_root)}")

        if item.is_dir():
            validate_directory_tree(item, sandbox_root)

        elif not item.is_file():
            raise ValueError(f"Unsupported filesystem object: {relative_path(item, sandbox_root)}")


def validate_source_and_destination(path: Path, destination: Path, sandbox_root: Path) -> None:

    validate_source(path)

    if destination.is_symlink():
        raise PermissionError("Symbolic links are not supported")

    if destination == path:
        raise ValueError("Source and destination cannot be the same")

    if path.is_dir() and destination.is_relative_to(path):
        raise ValueError("Destination cannot be a descendant of the source")

    if destination.exists():
        raise FileExistsError("Destination already exists")

    if not destination.parent.exists():
        raise FileNotFoundError("Destination parent does not exist")

    if not destination.parent.is_dir():
        raise NotADirectoryError("Destination parent is not a directory")

    if path.is_dir():
        validate_directory_tree(path, sandbox_root)


def manage_create(path: Path, create_parents: bool, sandbox_root: Path) -> ManagePathResponse:
    path.mkdir(parents=create_parents, exist_ok=False)
    return ManagePathResponse(option="create", path=relative_path(path, sandbox_root), success=True)


def manage_delete(path: Path, recursive: bool, sandbox_root: Path):
    validate_source(path)

    if path.is_file():
        path.unlink()
    elif recursive:
        validate_directory_tree(path, sandbox_root)
        shutil.rmtree(path)
    else:
        path.rmdir()
    return ManagePathResponse(option="delete", path=relative_path(path, sandbox_root), success=True)


def manage_move(path: Path, destination: Path, sandbox_root: Path) -> ManagePathResponse:
    validate_source_and_destination(path, destination, sandbox_root)
    path.rename(destination)
    return ManagePathResponse(
        option="move",
        path=relative_path(path, sandbox_root),
        success=True,
        destination=relative_path(destination, sandbox_root),
    )


def manage_copy(path: Path, destination: Path, sandbox_root: Path) -> ManagePathResponse:
    validate_source_and_destination(path, destination, sandbox_root)

    if path.is_file():
        shutil.copy2(path, destination)
    else:
        shutil.copytree(path, destination)
    return ManagePathResponse(
        option="copy",
        path=relative_path(path, sandbox_root),
        success=True,
        destination=relative_path(destination, sandbox_root),
    )


@tool
def manage_path(
    params: ManagePathParameters, runtime: ToolRuntime[AgentContext]
) -> ManagePathResponse:
    """Create, delete, copy, or move a file or directory in the workspace."""
    sandbox_root = runtime.context.root_path.resolve()
    resolved_path = resolve_workspace_path(params.path, sandbox_root)

    match params.option:
        case "create":
            return manage_create(resolved_path, params.create_parents, sandbox_root)
        case "delete":
            return manage_delete(path=resolved_path, recursive=params.recursive, sandbox_root=sandbox_root)
        case "copy":
            resolved_destination = resolve_workspace_path(params.destination, sandbox_root)
            return manage_copy(resolved_path, resolved_destination, sandbox_root)
        case "move":
            resolved_destination = resolve_workspace_path(params.destination, sandbox_root)
            return manage_move(resolved_path, resolved_destination, sandbox_root)
        case _:
            raise ValueError("invalid option")


if __name__ == "__main__":

    from tempfile import TemporaryDirectory
    from types import SimpleNamespace

    with TemporaryDirectory(prefix="manage_path_test_") as temp_dir:
        sandbox_root = Path(temp_dir).resolve()
        runtime = SimpleNamespace(
            context=AgentContext(root_path=sandbox_root)
        )

        original = sandbox_root / "test.txt"
        original.write_text("Test content", encoding="utf-8")

        # Create directory
        print(manage_path.func(
            params=ManagePathOptionCreate(path="test_dir"), runtime=runtime
        ))

        # Copy file
        print(manage_path.func(
            params=ManagePathOptionCopy(
                path="test.txt", destination="test_dir/copied.txt"
            ),
            runtime=runtime,
        ))

        # Move file
        print(manage_path.func(
            params=ManagePathOptionMove(
                path="test_dir/copied.txt", destination="test_dir/moved.txt"
            ),
            runtime=runtime,
        ))

        # Copy directory
        print(manage_path.func(
            params=ManagePathOptionCopy(
                path="test_dir", destination="backup"
            ),
            runtime=runtime,
        ))

        # Move directory
        print(manage_path.func(
            params=ManagePathOptionMove(
                path="backup", destination="renamed_backup"
            ),
            runtime=runtime,
        ))

        # Delete directory recursively
        print(manage_path.func(
            params=ManagePathOptionDelete(path="renamed_backup", recursive=True),
            runtime=runtime,
        ))

        # Delete file
        print(manage_path.func(
            params=ManagePathOptionDelete(path="test_dir/moved.txt"),
            runtime=runtime,
        ))

        # Delete empty directory
        print(manage_path.func(
            params=ManagePathOptionDelete(path="test_dir"), runtime=runtime
        ))

        assert original.read_text(encoding="utf-8") == "Test content"
        assert not (sandbox_root / "test_dir").exists()
        assert not (sandbox_root / "backup").exists()
        assert not (sandbox_root / "renamed_backup").exists()

    print("All basic operation tests passed")
