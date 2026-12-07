# Agent tools

Tool implementations live under `src/tools/`. The agent receives its tools
from the central `TOOLS` collection in `src/tools/registry.py`; this is the
source of truth for the tools currently exposed to the model.

## Available tools

| Tool | Purpose | Main arguments |
|---|---|---|
| `create_file` | Create a new UTF-8 file; optionally write initial content. Fails if the file exists. | `params.path`, `params.content` |
| `read_file` | Read a file, optionally limiting the inclusive line range. | `params.path`, `params.first_line`, `params.last_line` |
| `find_files` | Find regular files by a glob-style name pattern under a workspace directory. | `params.path_root`, `params.pattern_str` |
| `list_directory` | List immediate children of a workspace directory. | `params.path` |
| `edit_file` | Replace a unique occurrence of text in a file. | `params.path`, `params.old_text`, `params.new_text` |
| `manage_path` | Create, delete, copy, or move a workspace file or directory. | `params.option`, `params.path`; operation-specific `params.destination`, `params.recursive`, or `params.create_parents` |
| `search_files` | Search workspace files using literal text or a regular expression, with optional context and file filters. Requires `rg` on `PATH`. | `params.pattern_str`, `params.directory`, `params.regex`, `params.ignore_case`, `params.extensions`, `params.before`, `params.after`, `params.max_matches_per_file`, `params.timeout` |

All paths are resolved relative to the workspace root supplied through
`AgentContext`. The `manage_path` operation is selected by `params.option`
(`create`, `delete`, `copy`, or `move`); copy and move also require
`params.destination`.

## Registering the tools

When constructing the LangChain agent, import `TOOLS` and pass it as the
`tools` argument:

```python
from tools.registry import TOOLS

agent = create_agent(model=..., tools=TOOLS, ...)
```

The registry is deliberately separate so the active tool inventory and
wrapped descriptions can be reviewed in one place. Every tool in `TOOLS` uses
the workspace root supplied through `AgentContext`. `manage_path` and
`search_files` resolve paths against that runtime root; search additionally
requires ripgrep (`rg`) to be installed and available on `PATH`.
