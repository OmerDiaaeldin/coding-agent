from pathlib import Path
from tools.edit_file.schema import EditFileParameters, EditFileResponse
import tempfile
import shutil
from langchain.tools import tool, ToolRuntime
from context import AgentContext

@tool
def edit_file(params: EditFileParameters,runtime: ToolRuntime[AgentContext]) -> EditFileResponse:
    """
    use this tool to edit files. you need to provide a unique substring in the text file and what it will be replaced with
    """
    sandbox_root = runtime.context.root_path.resolve()
    resolved_path = (sandbox_root / params.path).resolve(strict=False)

    if not resolved_path.is_relative_to(sandbox_root):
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
        path=str(resolved_path.relative_to(sandbox_root)), success=True
    )

