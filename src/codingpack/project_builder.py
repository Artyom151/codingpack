import os
import subprocess
import sys
from pathlib import Path

from .colors import Colors


class ProjectBuilder:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)

    def _child_env(self) -> dict:
        env = os.environ.copy()
        env.setdefault("NG_CLI_ANALYTICS", "false")
        env.setdefault("CI", "true")
        return env

    def _run(self, cmd: list, cwd: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            cmd,
            cwd=cwd,
            check=False,
            env=self._child_env(),
            stdin=subprocess.DEVNULL,
        )

    def build(self, language: str, framework: str = None) -> bool:
        try:
            if language == "python":
                return self._build_python(framework)
            elif language == "javascript":
                return self._build_javascript(framework)
            elif language == "typescript":
                return self._build_typescript(framework)
            elif language == "go":
                return self._build_go(framework)
            elif language == "rust":
                return self._build_rust(framework)
            elif language == "java":
                return self._build_java(framework)
            elif language == "kotlin":
                return self._build_kotlin(framework)
            elif language == "csharp":
                return self._build_csharp(framework)
            elif language == "cpp":
                return self._build_cpp()
            elif language == "php":
                return self._build_php(framework)
            elif language == "ruby":
                return self._build_ruby(framework)
            elif language == "swift":
                return self._build_swift()
            elif language == "zig":
                return self._build_zig()
            elif language == "dart":
                return self._build_dart()
            elif language == "scala":
                return self._build_scala()
            else:
                return False
        except Exception as e:
            print(f"{Colors.FAIL}Build failed: {e}{Colors.ENDC}")
            return False

    def _build_python(self, framework):
        if framework in ["django", "flask", "fastapi", "aiohttp", "pyramid", "tornado"]:
            r = self._run(["pip", "install", "-r", "requirements.txt"], self.project_path)
            return r.returncode == 0
        return True

    def _build_javascript(self, framework):
        r1 = self._run(["npm", "install"], self.project_path)
        if r1.returncode != 0:
            return False
        if framework in ["react", "vue", "angular", "svelte"]:
            r2 = self._run(["npm", "run", "build"], self.project_path)
            return r2.returncode == 0
        return True

    def _build_typescript(self, framework):
        r1 = self._run(["npm", "install"], self.project_path)
        if r1.returncode != 0:
            return False
        r2 = self._run(["npm", "run", "build"], self.project_path)
        return r2.returncode == 0

    def _build_go(self, framework):
        r1 = self._run(["go", "mod", "tidy"], self.project_path)
        if r1.returncode != 0:
            return False
        r2 = self._run(["go", "build", "-o", "app"], self.project_path)
        return r2.returncode == 0

    def _build_rust(self, framework):
        r = self._run(["cargo", "build", "--release"], self.project_path)
        return r.returncode == 0

    def _build_java(self, framework):
        cmd = ["./mvnw", "clean", "package"] if (self.project_path / "mvnw").exists() else ["mvn", "clean", "package"]
        r = self._run(cmd, self.project_path)
        return r.returncode == 0

    def _build_kotlin(self, framework):
        cmd = ["./mvnw", "clean", "package"] if (self.project_path / "mvnw").exists() else ["mvn", "clean", "package"]
        r = self._run(cmd, self.project_path)
        return r.returncode == 0

    def _build_csharp(self, framework):
        r = self._run(["dotnet", "build", "-c", "Release"], self.project_path)
        return r.returncode == 0

    def _build_cpp(self):
        if not (self.project_path / "CMakeLists.txt").exists():
            return True
        r1 = self._run(["cmake", "-B", "build"], self.project_path)
        if r1.returncode != 0:
            return False
        r2 = self._run(["cmake", "--build", "build"], self.project_path)
        return r2.returncode == 0

    def _build_php(self, framework):
        if not (self.project_path / "composer.json").exists():
            return True
        r = self._run(["composer", "install"], self.project_path)
        return r.returncode == 0

    def _build_ruby(self, framework):
        if not (self.project_path / "Gemfile").exists():
            return True
        r = self._run(["bundle", "install"], self.project_path)
        return r.returncode == 0

    def _build_swift(self):
        r = self._run(["swift", "build", "-c", "release"], self.project_path)
        return r.returncode == 0

    def _build_zig(self):
        r = self._run(["zig", "build"], self.project_path)
        return r.returncode == 0

    def _build_dart(self):
        r = self._run(["flutter", "pub", "get"], self.project_path)
        return r.returncode == 0

    def _build_scala(self):
        cmd = ["./sbt", "compile"] if (self.project_path / "sbt").exists() else ["sbt", "compile"]
        r = self._run(cmd, self.project_path)
        return r.returncode == 0
