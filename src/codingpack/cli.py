import argparse
import sys
from pathlib import Path

from .colors import Colors
from .project_builder import ProjectBuilder
from .project_generator import ProjectGenerator

def main():
    parser = argparse.ArgumentParser(description="Coding Pack - Ultimate Project Generator")
    parser.add_argument("name", help="Project name")
    parser.add_argument("-l", "--language", required=True,
                       choices=["python", "javascript", "typescript", "go", "rust", "java",
                               "kotlin", "csharp", "cpp", "php", "ruby", "swift", "zig", "dart", "scala"],
                       help="Programming language")
    parser.add_argument("-f", "--framework", help="Framework (optional)")
    parser.add_argument("-p", "--path", default=".", help="Project path")
    parser.add_argument("-b", "--build", action="store_true", help="Build the project")

    args = parser.parse_args()

    project_path = Path(args.path) / args.name

    print(f"{Colors.BOLD}{Colors.HEADER}Coding Pack - Project Generator{Colors.ENDC}\n")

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
        print(f"{Colors.FAIL}Unsupported language/framework combination{Colors.ENDC}")
        sys.exit(1)

    print(f"{Colors.CYAN}Creating {args.language} project '{args.name}'...{Colors.ENDC}")
    mapping[key]()

    print(f"{Colors.GREEN}✓ Project created successfully at {project_path}{Colors.ENDC}")

    if args.build:
        print(f"\n{Colors.CYAN}Building project...{Colors.ENDC}")
        builder = ProjectBuilder(project_path)
        if builder.build(args.language, args.framework):
            print(f"{Colors.GREEN}✓ Build completed successfully{Colors.ENDC}")
        else:
            print(f"{Colors.WARNING}⚠ Build completed with warnings{Colors.ENDC}")

    print(f"\n{Colors.BOLD}Next steps:{Colors.ENDC}")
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
        if args.framework in ["react", "vue", "angular", "svelte"]:
            print(f"  npm start")
        else:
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
