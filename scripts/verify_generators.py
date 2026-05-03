#!/usr/bin/env python3

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from codingpack import ProjectGenerator

METHOD = {
    ("python", None): "generate_python_simple",
    ("python", "django"): "generate_python_django",
    ("python", "flask"): "generate_python_flask",
    ("python", "fastapi"): "generate_python_fastapi",
    ("python", "aiohttp"): "generate_python_aiohttp",
    ("python", "pyramid"): "generate_python_pyramid",
    ("python", "tornado"): "generate_python_tornado",
    ("javascript", None): "generate_javascript_node",
    ("javascript", "express"): "generate_javascript_express",
    ("javascript", "react"): "generate_javascript_react",
    ("javascript", "vue"): "generate_javascript_vue",
    ("javascript", "angular"): "generate_javascript_angular",
    ("javascript", "nextjs"): "generate_javascript_nextjs",
    ("javascript", "nuxt"): "generate_javascript_nuxt",
    ("javascript", "svelte"): "generate_javascript_svelte",
    ("typescript", None): "generate_typescript_node",
    ("typescript", "react"): "generate_typescript_react",
    ("typescript", "angular"): "generate_typescript_angular",
    ("typescript", "nestjs"): "generate_typescript_nestjs",
    ("go", None): "generate_go_simple",
    ("go", "gin"): "generate_go_gin",
    ("go", "echo"): "generate_go_echo",
    ("rust", None): "generate_rust_axum",
    ("rust", "actix"): "generate_rust_actix",
    ("java", None): "generate_java_spring",
    ("java", "micronaut"): "generate_java_micronaut",
    ("kotlin", None): "generate_kotlin_spring",
    ("csharp", None): "generate_csharp_aspnet",
    ("csharp", "console"): "generate_csharp_console",
    ("cpp", None): "generate_cpp_restbed",
    ("php", None): "generate_php_laravel",
    ("php", "symfony"): "generate_php_symfony",
    ("ruby", None): "generate_ruby_rails",
    ("ruby", "sinatra"): "generate_ruby_sinatra",
    ("swift", None): "generate_swift_vapor",
    ("zig", None): "generate_zig_http",
    ("dart", None): "generate_dart_flutter",
    ("scala", None): "generate_scala_play",
}

KEYS = list(METHOD.keys())

CS_PROJECT_ROOT = "__CSROOT__"

REQUIRED_EXTRA = {
    ("javascript", "angular"): ["tsconfig.app.json"],
    ("typescript", "angular"): ["tsconfig.app.json"],
    ("csharp", None): [CS_PROJECT_ROOT],
    ("csharp", "console"): [CS_PROJECT_ROOT],
    ("go", None): ["go.mod"],
    ("go", "gin"): ["go.mod"],
    ("go", "echo"): ["go.mod"],
    ("rust", None): ["Cargo.toml"],
    ("rust", "actix"): ["Cargo.toml"],
    ("scala", None): ["project/plugins.sbt", "project/build.properties"],
    ("kotlin", None): ["pom.xml"],
    ("java", None): ["pom.xml"],
    ("java", "micronaut"): ["pom.xml"],
    ("swift", None): ["Package.swift"],
    ("zig", None): ["build.zig"],
    ("dart", None): ["pubspec.yaml"],
    ("typescript", "nestjs"): ["nest-cli.json"],
}


def label(key):
    lang, fw = key
    return f"{lang}/{fw or 'default'}"


def name_for(key):
    return label(key).replace("/", "_").replace(" ", "")


def which(cmd):
    return shutil.which(cmd) is not None


def run(cmd, cwd, timeout=300, env=None):
    return subprocess.run(
        cmd,
        cwd=cwd,
        check=False,
        timeout=timeout,
        capture_output=True,
        text=True,
        env=env,
        stdin=subprocess.DEVNULL,
    )


def verify_python_ast(root: Path):
    for p in root.rglob("*.py"):
        if "__pycache__" in p.parts:
            continue
        ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
    cr = run([sys.executable, "-m", "compileall", "-q", str(root)], root, timeout=120)
    if cr.returncode != 0:
        raise RuntimeError(cr.stderr[-800:])


def validate_json_files(root: Path):
    skip = {"node_modules", "target", "dist", "build"}
    for p in root.rglob("*.json"):
        if skip & set(p.parts):
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise RuntimeError(f"{p.relative_to(root)}: {e}")


def extra_files(proj: Path, key):
    for rel in REQUIRED_EXTRA.get(key, []):
        if rel == CS_PROJECT_ROOT:
            if not list(proj.glob("*.csproj")):
                raise RuntimeError("missing *.csproj at project root")
        elif not (proj / rel).exists():
            raise RuntimeError(f"missing {rel}")


def quick_scan(proj: Path, key):
    if (proj / "manage.py").exists():
        return
    if any(proj.rglob("*.py")):
        verify_python_ast(proj)
    if (proj / "package.json").exists():
        json.loads((proj / "package.json").read_text(encoding="utf-8"))
    validate_json_files(proj)
    extra_files(proj, key)


def npm_env():
    e = os.environ.copy()
    e.setdefault("NG_CLI_ANALYTICS", "false")
    e.setdefault("CI", "true")
    return e


def toolchain_build(proj: Path):
    if (proj / "package.json").exists():
        if not which("npm"):
            return ["SKIP npm"]
        r1 = run(["npm", "install", "--no-audit", "--no-fund"], proj, timeout=240, env=npm_env())
        if r1.returncode != 0:
            return [f"npm install:\n{r1.stderr[-1500:]}"]
        r2 = run(["npm", "run", "build"], proj, timeout=300, env=npm_env())
        if r2.returncode != 0:
            return [f"npm build:\n{r2.stderr[-1500:]}"]
        return []
    if (proj / "go.mod").exists():
        if not which("go"):
            return ["SKIP go"]
        out = proj / "_v_bin"
        r = run(["go", "build", "-o", str(out), "."], proj, timeout=180)
        out.unlink(missing_ok=True)
        return [] if r.returncode == 0 else [r.stderr[-1500:]]
    if (proj / "Cargo.toml").exists():
        if not which("cargo"):
            return ["SKIP cargo"]
        r = run(["cargo", "check"], proj, timeout=300)
        return [] if r.returncode == 0 else [r.stderr[-1500:]]
    poms = [p for p in proj.rglob("pom.xml") if "target" not in p.parts]
    if poms:
        if not which("mvn"):
            return ["SKIP mvn"]
        root_poms = [p for p in poms if p.parent == proj]
        cwd = root_poms[0].parent if root_poms else min(poms, key=lambda x: len(x.parts)).parent
        r = run(["mvn", "-q", "-DskipTests", "package"], cwd, timeout=480)
        return [] if r.returncode == 0 else [r.stderr[-2000:]]
    if list(proj.glob("*.csproj")):
        if not which("dotnet"):
            return ["SKIP dotnet"]
        r = run(["dotnet", "build", "-c", "Release", "-v", "q"], proj, timeout=300)
        ok = r.returncode == 0
        return [] if ok else [r.stdout[-600:] + r.stderr[-600:]]
    if (proj / "CMakeLists.txt").exists():
        if not which("cmake"):
            return ["SKIP cmake"]
        r1 = run(["cmake", "-B", "build"], proj, timeout=120)
        if r1.returncode != 0:
            return [r1.stderr[-1500:]]
        r2 = run(["cmake", "--build", "build"], proj, timeout=300)
        return [] if r2.returncode == 0 else [r2.stderr[-1500:]]
    if (proj / "build.zig").exists():
        if not which("zig"):
            return ["SKIP zig"]
        r = run(["zig", "build"], proj, timeout=180)
        return [] if r.returncode == 0 else [r.stderr[-1500:]]
    if (proj / "Package.swift").exists():
        if not which("swift"):
            return ["SKIP swift"]
        r = run(["swift", "build"], proj, timeout=300)
        return [] if r.returncode == 0 else [r.stderr[-1500:]]
    if (proj / "pubspec.yaml").exists():
        if not which("flutter"):
            return ["SKIP flutter"]
        r = run(["flutter", "pub", "get"], proj, timeout=240)
        return [] if r.returncode == 0 else [r.stderr[-1200:]]
    sbt_here = (proj / "build.sbt").exists()
    plug = proj / "project" / "plugins.sbt"
    if sbt_here and plug.exists():
        if not which("sbt"):
            return ["SKIP sbt"]
        r = run(["sbt", "-batch", "compile"], proj, timeout=480)
        return [] if r.returncode == 0 else [r.stderr[-1800:]]
    if (proj / "composer.json").exists() and list(proj.glob("*.php")):
        if not which("php"):
            return ["SKIP php"]
        errs = []
        for p in [x for x in proj.rglob("*.php") if "vendor" not in x.parts][:20]:
            r = run(["php", "-l", str(p)], proj)
            if r.returncode != 0:
                errs.append(str(p.relative_to(proj)))
        return errs
    rb = proj / "app.rb"
    if rb.exists():
        if not which("ruby"):
            return ["SKIP ruby"]
        r = run(["ruby", "-c", str(rb)], proj)
        return [] if r.returncode == 0 else [r.stderr[-600:]]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="Run npm/go/cargo/mvn/dotnet/cmake/…")
    ap.add_argument("--base", type=Path, default=Path("/tmp/codingpack_verify"))
    ns = ap.parse_args()
    assert len(KEYS) == len(METHOD) == 38

    base = ns.base
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)

    failures = []
    skipped = []

    for key in KEYS:
        tag = label(key)
        pname = name_for(key)
        proj = base / pname
        proj.mkdir(parents=True)
        gen = ProjectGenerator(pname, proj)
        print(f"[gen] {tag}", flush=True)
        try:
            getattr(gen, METHOD[key])()
            quick_scan(proj, key)
        except Exception as e:
            failures.append((tag, f"quick: {e}"))
            continue
        if ns.full:
            te = toolchain_build(proj)
            skips = [x for x in te if str(x).startswith("SKIP")]
            hard = [x for x in te if not str(x).startswith("SKIP")]
            skipped.extend([(tag, s) for s in skips])
            if hard:
                failures.append((tag, "toolchain: " + " | ".join(hard)))

    print("\n=== summary ===", flush=True)
    print(f" stacks: {len(KEYS)}\n dir: {base}\n mode: {'quick+toolchain' if ns.full else 'quick only'}")
    if failures:
        print(f"\nFAILED {len(failures)}:")
        for t, msg in failures:
            print(f"  ■ {t}\n    {msg[:3500]}")
        sys.exit(1)
    print("\nPASS quick checks for all stacks.")
    if skipped:
        print(f"(skipped {len(skipped)} toolchain steps — установите инструменты для полной сборки)")
    sys.exit(0)


if __name__ == "__main__":
    main()
