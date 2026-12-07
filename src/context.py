from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class AgentContext:
    root_path: Path