import subprocess
import sys
from pathlib import Path

from .colors import Colors

class ProjectBuilder:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)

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
            subprocess.run(["pip", "install", "-r", "requirements.txt"], cwd=self.project_path, check=False)
        return True

    def _build_javascript(self, framework):
        subprocess.run(["npm", "install"], cwd=self.project_path, check=False)
        if framework in ["react", "vue", "angular", "svelte"]:
            subprocess.run(["npm", "run", "build"], cwd=self.project_path, check=False)
        return True

    def _build_typescript(self, framework):
        subprocess.run(["npm", "install"], cwd=self.project_path, check=False)
        subprocess.run(["npm", "run", "build"], cwd=self.project_path, check=False)
        return True

    def _build_go(self, framework):
        subprocess.run(["go", "mod", "tidy"], cwd=self.project_path, check=False)
        subprocess.run(["go", "build", "-o", "app"], cwd=self.project_path, check=False)
        return True

    def _build_rust(self, framework):
        subprocess.run(["cargo", "build", "--release"], cwd=self.project_path, check=False)
        return True

    def _build_java(self, framework):
        subprocess.run(["./mvnw", "clean", "package"] if (self.project_path / "mvnw").exists()
                      else ["mvn", "clean", "package"], cwd=self.project_path, check=False)
        return True

    def _build_kotlin(self, framework):
        subprocess.run(["./mvnw", "clean", "package"] if (self.project_path / "mvnw").exists()
                      else ["mvn", "clean", "package"], cwd=self.project_path, check=False)
        return True

    def _build_csharp(self, framework):
        subprocess.run(["dotnet", "build", "-c", "Release"], cwd=self.project_path, check=False)
        return True

    def _build_cpp(self):
        if (self.project_path / "CMakeLists.txt").exists():
            subprocess.run(["cmake", "-B", "build"], cwd=self.project_path, check=False)
            subprocess.run(["cmake", "--build", "build"], cwd=self.project_path, check=False)
        return True

    def _build_php(self, framework):
        if (self.project_path / "composer.json").exists():
            subprocess.run(["composer", "install"], cwd=self.project_path, check=False)
        return True

    def _build_ruby(self, framework):
        if (self.project_path / "Gemfile").exists():
            subprocess.run(["bundle", "install"], cwd=self.project_path, check=False)
        return True

    def _build_swift(self):
        subprocess.run(["swift", "build", "-c", "release"], cwd=self.project_path, check=False)
        return True

    def _build_zig(self):
        subprocess.run(["zig", "build"], cwd=self.project_path, check=False)
        return True

    def _build_dart(self):
        subprocess.run(["flutter", "pub", "get"], cwd=self.project_path, check=False)
        return True

    def _build_scala(self):
        subprocess.run(["./sbt", "compile"] if (self.project_path / "sbt").exists()
                      else ["sbt", "compile"], cwd=self.project_path, check=False)
        return True
