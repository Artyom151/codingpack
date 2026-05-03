import argparse
import sys
from pathlib import Path

from .colors import Colors
from .project_builder import ProjectBuilder
from .project_generator import ProjectGenerator
from .ui import (
    Terminal,
    frameworks_for,
    prompt_choice,
    prompt_language,
    prompt_project_name,
    prompt_line,
    prompt_yes,
)


def main():
    lang_choices = [
        "python",
        "javascript",
        "typescript",
        "go",
        "rust",
        "java",
        "kotlin",
        "csharp",
        "cpp",
        "php",
        "ruby",
        "swift",
        "zig",
        "dart",
        "scala",
    ]

    parser = argparse.ArgumentParser(
        description=(
            "Coding Pack — генератор проектов. "
            "Запуск без аргументов открывает интерактивный режим с графическим ASCII-интерфейсом."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Примеры:\n"
            "  codingpack                          интерактивный режим\n"
            "  codingpack myapp -l python\n"
            "  codingpack api -l typescript -f nestjs -p ~/src -b\n"
            "\n"
            "Отключить ANSI: --no-color"
        ),
    )
    parser.add_argument("--no-color", action="store_true", help="без цветов и градиентов")
    parser.add_argument("name", nargs="?", default=None, help="имя каталога проекта")
    parser.add_argument(
        "-l",
        "--language",
        required=False,
        choices=lang_choices,
        default=None,
        help="язык (в интерактиве можно выбрать из меню)",
    )
    parser.add_argument("-f", "--framework", default=None, help="фреймворк (необязательно)")
    parser.add_argument("-p", "--path", default=".", help="родительский каталог")
    parser.add_argument("-b", "--build", action="store_true", help="сборка после генерации")

    args = parser.parse_args()

    term = Terminal(colors=not args.no_color)
    ce = Colors.ENDC if not args.no_color else ""
    bold = Colors.BOLD if not args.no_color else ""
    hdr = Colors.HEADER if not args.no_color else ""
    fail = Colors.FAIL if not args.no_color else ""
    green = Colors.GREEN if not args.no_color else ""
    warn = Colors.WARNING if not args.no_color else ""

    wizard_flow = args.name is None or args.language is None
    full_tui = args.name is None and args.language is None

    if wizard_flow:
        term.banner()
        if args.name is None:
            args.name = prompt_project_name(term)
        if args.language is None:
            args.language = prompt_language(term)
        if args.framework is None:
            args.framework = prompt_choice(
                term,
                f"Стек · {args.language}",
                frameworks_for(args.language),
            )
        if full_tui:
            args.path = prompt_line(term, "  родительская папка", args.path or ".")
            args.build = prompt_yes(term, "  запустить сборку после генерации (-b)", default_no=True)
        term.rule(" поехали ")
        print()
    else:
        print(f"{bold}{hdr}Coding Pack — Project Generator{ce}\n")

    project_path = Path(args.path).expanduser().resolve() / args.name

    generator = ProjectGenerator(args.name, project_path)

    mapping = {
        ("python", None): generator.generate_python_simple,
        ("python", "django"): generator.generate_python_django,
        ("python", "flask"): generator.generate_python_flask,
        ("python", "fastapi"): generator.generate_python_fastapi,
        ("python", "aiohttp"): generator.generate_python_aiohttp,
        ("python", "pyramid"): generator.generate_python_pyramid,
        ("python", "tornado"): generator.generate_python_tornado,
        ("javascript", None): generator.generate_javascript_node,
        ("javascript", "express"): generator.generate_javascript_express,
        ("javascript", "react"): generator.generate_javascript_react,
        ("javascript", "vue"): generator.generate_javascript_vue,
        ("javascript", "angular"): generator.generate_javascript_angular,
        ("javascript", "nextjs"): generator.generate_javascript_nextjs,
        ("javascript", "nuxt"): generator.generate_javascript_nuxt,
        ("javascript", "svelte"): generator.generate_javascript_svelte,
        ("typescript", None): generator.generate_typescript_node,
        ("typescript", "react"): generator.generate_typescript_react,
        ("typescript", "angular"): generator.generate_typescript_angular,
        ("typescript", "nestjs"): generator.generate_typescript_nestjs,
        ("go", None): generator.generate_go_simple,
        ("go", "gin"): generator.generate_go_gin,
        ("go", "echo"): generator.generate_go_echo,
        ("rust", None): generator.generate_rust_axum,
        ("rust", "actix"): generator.generate_rust_actix,
        ("java", None): generator.generate_java_spring,
        ("java", "micronaut"): generator.generate_java_micronaut,
        ("kotlin", None): generator.generate_kotlin_spring,
        ("csharp", None): generator.generate_csharp_aspnet,
        ("csharp", "console"): generator.generate_csharp_console,
        ("cpp", None): generator.generate_cpp_restbed,
        ("php", None): generator.generate_php_laravel,
        ("php", "symfony"): generator.generate_php_symfony,
        ("ruby", None): generator.generate_ruby_rails,
        ("ruby", "sinatra"): generator.generate_ruby_sinatra,
        ("swift", None): generator.generate_swift_vapor,
        ("zig", None): generator.generate_zig_http,
        ("dart", None): generator.generate_dart_flutter,
        ("scala", None): generator.generate_scala_play,
    }

    key = (args.language, args.framework)
    if key not in mapping:
        print(f"{fail}Unsupported language/framework combination{ce}")
        sys.exit(1)

    msg = f"Creating {args.language} project '{args.name}'…"
    if term.colors:
        print(term.gradient_horizontal(msg, (56, 189, 248), (244, 114, 182)))
    else:
        print(msg)

    mapping[key]()

    ok = f"✓ Project created successfully at {project_path}"
    if term.colors:
        print(term.gradient_horizontal(ok, (52, 211, 153), (134, 239, 172)))
    else:
        print(ok)

    if args.build:
        print()
        if term.colors:
            print(term.gradient_horizontal("Building project…", (147, 197, 253), (251, 207, 232)))
        else:
            print("Building project…")
        builder = ProjectBuilder(project_path)
        if builder.build(args.language, args.framework):
            print(f"{green}✓ Build completed successfully{ce}")
        else:
            print(f"{warn}⚠ Build completed with warnings{ce}")

    print(f"\n{bold}Next steps:{ce}")
    print(f"  cd {project_path}")

    if args.language == "python":
        print(f"  python -m venv venv")
        print(f"  source venv/bin/activate  # or venv\\Scripts\\activate on Windows")
        print(f"  pip install -r requirements.txt")
        if args.framework == "django":
            print(f"  python manage.py migrate")
            print(f"  python manage.py runserver")
        elif args.framework == "flask":
            print(f"  python app.py")
        elif args.framework == "fastapi":
            print(f"  python main.py")
        else:
            print(f"  python main.py")
    elif args.language == "javascript":
        print(f"  npm install")
        print(f"  npm start")
    elif args.language == "typescript":
        print(f"  npm install")
        print(f"  npm run build")
        print(f"  npm start")
    elif args.language == "go":
        print(f"  go mod tidy")
        print(f"  go run main.go")
    elif args.language == "rust":
        print(f"  cargo run")
    elif args.language == "java":
        print(f"  ./mvnw spring-boot:run  # or mvn spring-boot:run")
    elif args.language == "kotlin":
        print(f"  ./mvnw spring-boot:run  # or mvn spring-boot:run")
    elif args.language == "csharp":
        print(f"  dotnet run")
    elif args.language == "cpp":
        print(f"  mkdir build && cd build")
        print(f"  cmake .. && make")
        print(f"  ./{args.name}")
    elif args.language == "php":
        print(f"  composer install")
        if args.framework == "laravel":
            print(f"  php artisan serve")
        else:
            print(f"  php -S localhost:8000 public/index.php")
    elif args.language == "ruby":
        print(f"  bundle install")
        if args.framework == "rails":
            print(f"  rails server")
        else:
            print(f"  ruby app.rb")
    elif args.language == "swift":
        print(f"  swift run")
    elif args.language == "zig":
        print(f"  zig build run")
    elif args.language == "dart":
        print(f"  flutter run")
    elif args.language == "scala":
        print(f"  sbt run")
