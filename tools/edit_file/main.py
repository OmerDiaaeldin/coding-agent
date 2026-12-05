from pathlib import Path
from schema import EditFileParameters, EditFileResponse
import tempfile
import shutil

SANDBOX_ROOT = Path(__file__).resolve().parent
RESOLVED_SANDBOX_ROOT = SANDBOX_ROOT.resolve()


def edit_file(params: EditFileParameters) -> EditFileResponse:
    resolved_path = (RESOLVED_SANDBOX_ROOT / params.path).resolve(strict=False)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError("you do not have permission to edit a file in this path")

    if not resolved_path.exists():
        raise ValueError("path provided does not exist")

    if not resolved_path.is_file():
        raise ValueError("path provided is not a file")

    old_content = resolved_path.read_text(encoding="utf-8", newline="")
    old_count = old_content.count(params.old_text)
    if old_count == 0:
        raise ValueError("old text not found in file")
    if old_count > 1:
        raise ValueError("old text found more than once in file")
    new_content = old_content.replace(params.old_text, params.new_text)

    # doing the edits via temporaryfile to avoid corrupting the original file
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=resolved_path.parent,
            delete=False,
            newline="",
        ) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(new_content)

        shutil.copymode(resolved_path, tmp_path)
        tmp_path.replace(resolved_path)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    return EditFileResponse(
        path=str(resolved_path.relative_to(RESOLVED_SANDBOX_ROOT)), success=True
    )


if __name__ == "__main__":
    edit_file(
        EditFileParameters(path="test.txt", old_text="Hello", new_text="new text")
    )
    print("file edited successfully")
