from pathlib import Path
import shutil
from schema import (
    ManagePathOptionCopy,
    ManagePathOptionCreate,
    ManagePathResponse,
    ManagePathParameters,
    ManagePathOptionDelete,
    ManagePathOptionMove,
)

SANDBOX_ROOT = Path(__file__).resolve().parent
RESOLVED_SANDBOX_ROOT = SANDBOX_ROOT.resolve()


def resolve_workspace_path(value: str) -> Path:
    if "\x00" in value:
        raise ValueError("Path must not contain NUL characters")

    requested_path = RESOLVED_SANDBOX_ROOT / value

    if not requested_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("Path is outside the sandbox")

    relative_path = requested_path.relative_to(RESOLVED_SANDBOX_ROOT)

    if ".." in relative_path.parts:
        raise PermissionError("Parent directory traversal is not allowed")

    current_path = RESOLVED_SANDBOX_ROOT

    for part in relative_path.parts:
        current_path = current_path / part

        if current_path.is_symlink():
            raise PermissionError("Symbolic links are not supported")

    resolved_path = requested_path.resolve(strict=False)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("Path is outside the sandbox")

    if resolved_path == RESOLVED_SANDBOX_ROOT:
        raise PermissionError("Cannot act on the sandbox root")

    return resolved_path


def relative_path(path: Path) -> str:
    return str(path.relative_to(RESOLVED_SANDBOX_ROOT))


def validate_source(path: Path) -> None:
    if path.is_symlink():
        raise PermissionError("Symbolic links are not supported")

    if not path.exists():
        raise FileNotFoundError("The path does not exist")

    if not (path.is_file() or path.is_dir()):
        raise ValueError("Path is not a regular file or directory")


def validate_directory_tree(path: Path) -> None:
    for item in path.iterdir():

        if item.is_symlink():
            raise PermissionError(f"Symbolic link found: {relative_path(item)}")

        if item.is_dir():
            validate_directory_tree(item)

        elif not item.is_file():
            raise ValueError(f"Unsupported filesystem object: {relative_path(item)}")


def validate_source_and_destination(path: Path, destination: Path) -> None:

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
        validate_directory_tree(path)


def manage_create(path: Path, create_parents: bool) -> ManagePathResponse:
    path.mkdir(parents=create_parents, exist_ok=False)
    return ManagePathResponse(option="create", path=relative_path(path), success=True)


def manage_delete(path: Path, recursive: bool):
    validate_source(path)

    if path.is_file():
        path.unlink()
    elif recursive:
        validate_directory_tree(path)
        shutil.rmtree(path)
    else:
        path.rmdir()
    return ManagePathResponse(option="delete", path=relative_path(path), success=True)


def manage_move(path: Path, destination: Path) -> ManagePathResponse:
    validate_source_and_destination(path, destination)
    path.rename(destination)
    return ManagePathResponse(
        option="move",
        path=relative_path(path),
        success=True,
        destination=relative_path(destination),
    )


def manage_copy(path: Path, destination: Path) -> ManagePathResponse:
    validate_source_and_destination(path, destination)

    if path.is_file():
        shutil.copy2(path, destination)
    else:
        shutil.copytree(path, destination)
    return ManagePathResponse(
        option="copy",
        path=relative_path(path),
        success=True,
        destination=relative_path(destination),
    )


def manage_path(params: ManagePathParameters) -> ManagePathParameters:
    resolved_path = resolve_workspace_path(params.path)

    match params.option:
        case "create":
            return manage_create(resolved_path, params.create_parents)
        case "delete":
            return manage_delete(path=resolved_path, recursive=params.recursive)
        case "copy":
            resolved_destination = resolve_workspace_path(params.destination)
            return manage_copy(resolved_path, resolved_destination)
        case "move":
            resolved_destination = resolve_workspace_path(params.destination)
            return manage_move(resolved_path, resolved_destination)
        case _:
            raise ValueError("invalid option")


if __name__ == "__main__":

    from tempfile import TemporaryDirectory

    with TemporaryDirectory(
        prefix="manage_path_test_", dir=RESOLVED_SANDBOX_ROOT
    ) as temp_dir:

        fixture = Path(temp_dir)
        base = relative_path(fixture)

        original = fixture / "test.txt"
        original.write_text("Test content", encoding="utf-8")

        # Create directory
        print(manage_path(ManagePathOptionCreate(path=f"{base}/test_dir")))

        # Copy file
        print(
            manage_path(
                ManagePathOptionCopy(
                    path=f"{base}/test.txt", destination=f"{base}/test_dir/copied.txt"
                )
            )
        )

        # Move file
        print(
            manage_path(
                ManagePathOptionMove(
                    path=f"{base}/test_dir/copied.txt",
                    destination=f"{base}/test_dir/moved.txt",
                )
            )
        )

        # Copy directory
        print(
            manage_path(
                ManagePathOptionCopy(
                    path=f"{base}/test_dir", destination=f"{base}/backup"
                )
            )
        )

        # Move directory
        print(
            manage_path(
                ManagePathOptionMove(
                    path=f"{base}/backup", destination=f"{base}/renamed_backup"
                )
            )
        )

        # Delete directory recursively
        print(
            manage_path(
                ManagePathOptionDelete(path=f"{base}/renamed_backup", recursive=True)
            )
        )

        # Delete file
        print(manage_path(ManagePathOptionDelete(path=f"{base}/test_dir/moved.txt")))

        # Delete empty directory
        print(manage_path(ManagePathOptionDelete(path=f"{base}/test_dir")))

        assert original.read_text(encoding="utf-8") == "Test content"
        assert not (fixture / "test_dir").exists()
        assert not (fixture / "backup").exists()
        assert not (fixture / "renamed_backup").exists()

    print("All basic operation tests passed")
