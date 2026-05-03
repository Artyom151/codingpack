from pathlib import Path

from setuptools import find_packages, setup

ROOT = Path(__file__).resolve().parent
LONG_DESC = (ROOT / "README.md").read_text(encoding="utf-8")

setup(
    name="codingpack",
    version="1.0.0",
    description="Ultimate multi-language project generator",
    long_description=LONG_DESC,
    long_description_content_type="text/markdown",
    author="Artyom151",
    url="https://github.com/Artyom151/codingpack",
    project_urls={
        "Repository": "https://github.com/Artyom151/codingpack",
        "Bug Tracker": "https://github.com/Artyom151/codingpack/issues",
        "Author": "https://github.com/Artyom151",
    },
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[],
    entry_points={
        "console_scripts": [
            "codingpack=codingpack.cli:main",
        ],
    },
)
