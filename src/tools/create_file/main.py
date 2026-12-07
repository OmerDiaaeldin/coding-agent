from tools.create_file.schema import CreateFileParameters, CreateFileResponse
from langchain.tools import tool, ToolRuntime
from context import AgentContext


@tool
def create_file(
    params: CreateFileParameters, runtime: ToolRuntime[AgentContext]
) -> CreateFileResponse:
    """
        This is a tool to create files. you can use it to create an empty 
        file or a file with initial content. if the file already 
        exists it will raise an error. So use only for new files
    """
    sandbox_root = runtime.context.root_path
    resolved_sandbox_root = sandbox_root.resolve()
    resolved_path = (resolved_sandbox_root / params.path).resolve(strict=False)

    if not resolved_path.is_relative_to(resolved_sandbox_root):
        raise PermissionError(
            "you do not have permission to create a file in this path"
        )

    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    with resolved_path.open("x", encoding="utf-8") as f:
        f.write(params.content)

    return CreateFileResponse(
        path=str(resolved_path.relative_to(resolved_sandbox_root)), success=True
    )
