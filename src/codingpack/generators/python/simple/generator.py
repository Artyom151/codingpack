class PythonSimpleMixin:
    def generate_python_simple(self):
        self._write_file(
            "main.py",
            "#!/usr/bin/env python3\n"
            + self._tp(
                """
                import sys

                def main():
                    print("Hello from Python!")
                    print(f"Python version: {sys.version}")
                    return 0

                if __name__ == "__main__":
                    sys.exit(main())
                """
            ),
        )
        self._make_executable("main.py")
        self._write_file("requirements.txt", "# Add your dependencies here\n")
        self._write_file(
            ".gitignore",
            self._tp(
                """
                __pycache__/
                *.py[cod]
                *$py.class
                *.so
                .Python
                env/
                venv/
                .env
                .venv
                *.egg-info/
                dist/
                build/
                """
            ),
        )
        self._write_file(
            "setup.py",
            self._tp(
                f"""
                from setuptools import setup, find_packages

                setup(
                    name="{self.project_name}",
                    version="1.0.0",
                    packages=find_packages(),
                    install_requires=[],
                    entry_points={{
                        "console_scripts": [
                            "{self.project_name}=main:main",
                        ],
                    }},
                )
                """
            ),
        )
