import subprocess
from pathlib import Path
import shutil
import json
from collections import defaultdict
from schema import (
    SearchResponse,
    SearchParameters,
    SearchLine,
    Submatch,
    FileSearchResult,
)

sandbox_root = Path(__file__).resolve().parent
resolved_sandbox_root = sandbox_root.resolve(strict=True)


def resolve_workspace_directory(directory: str) -> Path:
    return (resolved_sandbox_root / directory).resolve()


def parse_search_results(
    raw_results: subprocess.CompletedProcess[str],
) -> SearchResponse:
    try:
        return_code = raw_results.returncode
        if return_code == 1:
            return SearchResponse(
                success=True,
                matched_lines=0,
                total_matches=0,
                files=[],
                truncated=False,
                error=None,
            )
        if return_code == 0:
            file_search_lines = defaultdict(list)
            summary_stats = {}
            for line in raw_results.stdout.splitlines():
                dict_line = json.loads(line)
                # # return dict_line
                # {'type': 'context', 'data': {'path': {'text': '/Users/ismailomer/miscc/coding agent/temp_coding_stage/search_data/logs/server.log'}, 'lines': {'text': '09:00 INFO Server started\n'}, 'line_number': 1, 'absolute_offset': 0, 'submatches': []}}
                event_type = dict_line["type"]
                data = dict_line["data"]
                match event_type:
                    case "begin" | "end":
                        continue
                    case "context" | "match":
                        search_line = SearchLine(
                            line_number=data["line_number"],
                            content=data["lines"]["text"].rstrip("\r\n"),
                            is_match=event_type == "match",
                            submatches=[
                                Submatch(
                                    text=submatch["match"]["text"],
                                    start_byte=submatch["start"],
                                    end_byte=submatch["end"],
                                )
                                for submatch in data["submatches"]
                            ],
                        )
                        file_path = data["path"]["text"]
                        file_search_lines[
                            Path(file_path).relative_to(resolved_sandbox_root)
                        ].append(search_line)
                    case "summary":
                        summary_stats = data["stats"]

                # return dict_line
            # return (file_search_lines)
            file_search_result = [
                FileSearchResult(
                    path=str(file_path),
                    matched_lines=sum(line.is_match for line in lines),
                    lines=lines,
                )
                for file_path, lines in file_search_lines.items()
            ]
            return SearchResponse(
                success=True,
                matched_lines=summary_stats["matched_lines"],
                total_matches=summary_stats["matches"],
                files=file_search_result,
                truncated=False,
                error=None,
            )
        if return_code not in {0, 1}:
            return SearchResponse(
                success=False,
                matched_lines=0,
                total_matches=0,
                files=[],
                truncated=False,
                error=f"Ripgrep returned an error: {return_code} with message: {raw_results.stderr}",
            )
    except Exception as e:
        return SearchResponse(
            success=False,
            matched_lines=0,
            total_matches=0,
            files=[],
            truncated=False,
            error=str(e),
        )


def validate_search_parameters(params: SearchParameters) -> None:
    rg_path = shutil.which("rg")
    if rg_path is None:
        raise FileNotFoundError("Ripgrep is not installed or is not on PATH.")

    resolved_directory = resolve_workspace_directory(params.directory)

    if not resolved_sandbox_root.is_dir():
        raise NotADirectoryError(str(resolved_sandbox_root))

    if not resolved_directory.is_relative_to(resolved_sandbox_root):
        raise PermissionError("Search directory is outside the sandbox")

    if not resolved_directory.is_dir():
        raise NotADirectoryError(str(resolved_directory))


def search_files(params: SearchParameters) -> SearchResponse:
    validate_search_parameters(params)
    resolved_directory = resolve_workspace_directory(params.directory)

    rg_path = shutil.which("rg")
    command = []
    if rg_path is not None:
        command.append(rg_path)

    if params.ignore_case:
        command.append("-i")
    if params.extensions:
        for ext in params.extensions:
            command.extend(["-g", f"*{ext}"])
    if not params.regex:
        command.append("-F")

    if params.before:
        command.extend(["-B", str(params.before)])
    if params.after:
        command.extend(["-A", str(params.after)])
    command.extend(["-m", str(params.max_matches_per_file)])

    command.append("--json")

    command.extend(["--", params.pattern_str])

    command.append(str(resolved_directory))
    raw_result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=params.timeout,
    )
    result = parse_search_results(raw_result)

    return result


if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent
    SEARCH_DIR = BASE_DIR / "search_data"
    search_arguments = SearchParameters(
        directory=str(SEARCH_DIR),
        pattern_str="ERROR",
        ignore_case=True,
        extensions=[".log"],
        before=2,
        after=2,
        max_matches_per_file=50,
    )
    results = search_files(search_arguments)
    print(results)
