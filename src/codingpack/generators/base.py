import sys
from pathlib import Path
from textwrap import dedent


class ProjectGeneratorBase:
    def __init__(self, project_name: str, project_path: str):
        self.project_name = project_name
        self.project_path = Path(project_path)
        self.project_path.mkdir(parents=True, exist_ok=True)

    def _write_file(self, filepath: str, content: str) -> None:
        full_path = self.project_path / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

    def _make_executable(self, filepath: str) -> None:
        full_path = self.project_path / filepath
        if sys.platform != "win32":
            full_path.chmod(full_path.stat().st_mode | 0o755)

    def _tp(self, s: str) -> str:
        return dedent(s).strip("\n") + "\n"
