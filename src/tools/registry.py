"""Central registry for the coding agent's active workspace tools.

Import ``TOOLS`` from this module when constructing the LangChain agent. The
registry contains only tools that are intended to be exposed to the model and
that use the runtime ``AgentContext`` workspace root.
"""
from tools.create_file.main import create_file
from tools.edit_file.main import edit_file
from tools.find_files.main import find_files
from tools.list_directory.main import list_directory
from tools.manage_path.main import manage_path
from tools.read_file.main import read_file
from tools.search_file.main import search_files


TOOLS = [
    create_file,
    read_file,
    find_files,
    list_directory,
    edit_file,
    manage_path,
    search_files,
]

__all__ = ["TOOLS"]
