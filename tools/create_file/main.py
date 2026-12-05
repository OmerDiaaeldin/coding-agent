from pathlib import Path
from schema import CreateFileParameters, CreateFileResponse

SANDBOX_ROOT = Path(__file__).resolve().parent
RESOLVED_SANDBOX_ROOT = SANDBOX_ROOT.resolve(strict=True)


def create_file(params: CreateFileParameters) -> CreateFileResponse:
    resolved_path = (RESOLVED_SANDBOX_ROOT / params.path).resolve(strict=False)

    if not resolved_path.is_relative_to(RESOLVED_SANDBOX_ROOT):
        raise PermissionError(
            "you do not have permission to create a file in this path"
        )

    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    with resolved_path.open("x", encoding="utf-8") as f:
        f.write(params.content)

    return CreateFileResponse(
        path=str(resolved_path.relative_to(RESOLVED_SANDBOX_ROOT)), success=True
    )


if __name__ == "__main__":
    print(create_file(CreateFileParameters(path="test.txt", content="Hello, World!")))
