"""Storage layout for coach data (ledger, workspaces, bundled problems)."""

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
STATE_FILE = "state.json"
WORKSPACE_DIR = "workspace"
PACK_DIR = PACKAGE_DIR / "problems"

# Coach-only files live in this subfolder; contestants are told never to open it.
HIDDEN_DIR = "_coach"
SOLUTION_FILE = "main.py"


class CoachRoot:
    """Root directory holding ``state.json`` and ``workspace/``."""

    def __init__(self, root: Path | None = None):
        self.path = Path(root).resolve() if root else PACKAGE_DIR

    @property
    def state(self) -> Path:
        return self.path / STATE_FILE

    @property
    def workspace(self) -> Path:
        return self.path / WORKSPACE_DIR

    def session_dir(self, name: str) -> Path:
        return self.workspace / name

    def problem_dirs(self, name: str) -> list[Path]:
        session = self.session_dir(name)
        if not session.is_dir():
            return []
        return sorted(p for p in session.iterdir() if (p / HIDDEN_DIR).is_dir())
