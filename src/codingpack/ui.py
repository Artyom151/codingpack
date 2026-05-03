import os
import sys
from typing import List, Optional, Sequence, Tuple


def supports_rgb() -> bool:
    if os.environ.get("COLORTERM") in ("truecolor", "24bit"):
        return True
    term = os.environ.get("TERM", "")
    return "256color" in term or "konsole" in term.lower()


class Terminal:
    def __init__(self, colors: bool = True):
        if os.environ.get("NO_COLOR"):
            colors = False
        self.colors = colors and sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"

    def reset(self) -> str:
        return "\033[0m" if self.colors else ""

    def bold(self, s: str) -> str:
        return f"\033[1m{s}{self.reset()}" if self.colors else s

    def dim(self, s: str) -> str:
        return f"\033[2m{s}{self.reset()}" if self.colors else s

    def rgb_fg(self, r: int, g: int, b: int, text: str) -> str:
        if not self.colors:
            return text
        return f"\033[38;2;{r};{g};{b}m{text}{self.reset()}"

    def gradient_horizontal(self, text: str, start: Tuple[int, int, int], end: Tuple[int, int, int]) -> str:
        if not self.colors:
            return text
        chars = list(text)
        denom = max(len(chars) - 1, 1)
        out: List[str] = []
        if supports_rgb():
            sr, sg, sb = start
            er, eg, eb = end
            for j, ch in enumerate(chars):
                if ch == "\n":
                    out.append("\n")
                    continue
                t = j / denom
                r = int(sr + (er - sr) * t)
                g = int(sg + (eg - sg) * t)
                b = int(sb + (eb - sb) * t)
                out.append(self.rgb_fg(r, g, b, ch))
            return "".join(out)
        palette = [39, 63, 105, 147, 171, 212, 213, 219]
        for j, ch in enumerate(chars):
            if ch == "\n":
                out.append("\n")
                continue
            code = palette[int(j / max(len(chars), 1) * (len(palette) - 1))]
            out.append(f"\033[38;5;{code}m{ch}{self.reset()}")
        return "".join(out)

    def gradient_block(self, lines: Sequence[str]) -> str:
        if not self.colors or not supports_rgb():
            return "\n".join(lines)
        sr, sg, sb = 99, 102, 241
        mr, mg, mb = 168, 85, 247
        er, eg, eb = 236, 72, 153
        parts: List[str] = []
        for row_i, line in enumerate(lines):
            row_phase = row_i / max(len(lines) - 1, 1)
            br = int(sr + (er - sr) * row_phase * 0.35)
            bg = int(sg + (eg - sg) * row_phase * 0.35)
            bb = int(sb + (eb - sb) * row_phase * 0.35)
            col_chars = max(len(line) - 1, 1)
            for col_j, ch in enumerate(line):
                if ch.strip() == "":
                    parts.append(ch)
                    continue
                tc = col_j / col_chars
                tr = int(br + (mr - br) * tc)
                tg = int(bg + (mg - bg) * tc)
                tb = int(bb + (mb - bb) * tc)
                parts.append(self.rgb_fg(tr, tg, tb, ch))
            if row_i < len(lines) - 1:
                parts.append("\n")
        return "".join(parts)

    def banner(self) -> None:
        lines = [
            "",
            "    ██████╗ ██████╗ ██████╗ ██╗███╗   ██╗ ██████╗     ██████╗  █████╗  ██████╗██╗  ██╗",
            "   ██╔════╝██╔═══██╗██╔══██╗██║████╗  ██║██╔════╝     ██╔══██╗██╔══██╗██╔════╝██║ ██╔╝",
            "   ██║     ██║   ██║██║  ██║██║██╔██╗ ██║██║  ███╗    ██████╔╝███████║██║     █████╔╝ ",
            "   ██║     ██║   ██║██║  ██║██║██║╚██╗██║██║   ██║    ██╔═══╝ ██╔══██║██║     ██╔═██╗ ",
            "   ╚██████╗╚██████╔╝██████╔╝██║██║ ╚████║╚██████╔╝    ██║     ██║  ██║╚██████╗██║  ██╗",
            "    ╚═════╝ ╚═════╝ ╚═════╝ ╚═╝╚═╝  ╚═══╝ ╚═════╝     ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝",
            "",
            "              ─── multi-language · multi-framework · instant scaffold ───",
            "",
        ]
        block = self.gradient_block(lines)
        print(block)
        sub = self.gradient_horizontal(
            "           ⚡ one command · fifteen stacks · forty flavors ⚡           ",
            (120, 200, 255),
            (255, 140, 200),
        )
        print(sub)
        print()

    def frame_open(self) -> None:
        top = self.gradient_horizontal(
            " ╭────────────────────────────────────────────────────────────────────────────╮ ",
            (80, 160, 255),
            (255, 120, 180),
        )
        print(top)

    def frame_close(self) -> None:
        bot = self.gradient_horizontal(
            " ╰────────────────────────────────────────────────────────────────────────────╯ ",
            (255, 120, 180),
            (80, 160, 255),
        )
        print(bot)

    def rule(self, label: str) -> None:
        pad = max(0, (72 - len(label)) // 2)
        left = "─" * pad
        right = "─" * (72 - pad - len(label))
        line = f"{left}{label}{right}"
        print(self.gradient_horizontal(line, (99, 179, 237), (247, 168, 184)))

    def menu_header(self, title: str) -> None:
        print()
        self.frame_open()
        t = self.gradient_horizontal(f" │ {title:^72} │ ", (186, 170, 255), (255, 183, 213))
        print(t)
        self.frame_close()
        print()


def prompt_line(term: Terminal, prompt: str, default: Optional[str] = None) -> str:
    hint = f" [{default}]" if default else ""
    raw = term.gradient_horizontal(f"{prompt}{hint}: ", (147, 197, 253), (251, 207, 232))
    try:
        s = input(raw).strip()
    except EOFError:
        sys.exit(130)
    if not s and default is not None:
        return default
    return s


def prompt_choice(
    term: Terminal,
    title: str,
    items: Sequence[Tuple[Optional[str], str]],
) -> Optional[str]:
    term.menu_header(title)
    for i, (_, label) in enumerate(items, start=1):
        num = term.rgb_fg(147, 197, 253, f"{i:>2}")
        dot = term.dim(" · ")
        print(f"    {num}{dot}{label}")
    print()
    raw = prompt_line(term, "  номер варианта", "1")
    if not raw.isdigit():
        print(term.rgb_fg(239, 68, 68, "  нужно число из списка"))
        return prompt_choice(term, title, items)
    n = int(raw)
    if n < 1 or n > len(items):
        print(term.rgb_fg(239, 68, 68, "  нет такого пункта"))
        return prompt_choice(term, title, items)
    return items[n - 1][0]


def prompt_yes(term: Terminal, msg: str, default_no: bool = True) -> bool:
    suf = " [y/N]" if default_no else " [Y/n]"
    raw = prompt_line(term, msg + suf, "n" if default_no else "y").lower()
    if raw in ("y", "yes", "д", "да"):
        return True
    if raw in ("n", "no", "н", "нет"):
        return False
    return not default_no if raw == "" else default_no


def languages_ordered() -> List[str]:
    return [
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


def frameworks_for(lang: str) -> List[Tuple[Optional[str], str]]:
    m = {
        "python": [
            (None, "minimal · main.py"),
            ("django", "Django + REST заготовки"),
            ("flask", "Flask"),
            ("fastapi", "FastAPI"),
            ("aiohttp", "aiohttp"),
            ("pyramid", "Pyramid"),
            ("tornado", "Tornado"),
        ],
        "javascript": [
            (None, "Node.js"),
            ("express", "Express"),
            ("react", "React"),
            ("vue", "Vue"),
            ("angular", "Angular"),
            ("nextjs", "Next.js"),
            ("nuxt", "Nuxt"),
            ("svelte", "Svelte"),
        ],
        "typescript": [
            (None, "Node + TypeScript"),
            ("react", "React"),
            ("angular", "Angular"),
            ("nestjs", "NestJS"),
        ],
        "go": [
            (None, "net/http"),
            ("gin", "Gin"),
            ("echo", "Echo"),
        ],
        "rust": [
            (None, "Axum"),
            ("actix", "Actix"),
        ],
        "java": [
            (None, "Spring Boot"),
            ("micronaut", "Micronaut"),
        ],
        "kotlin": [
            (None, "Spring Boot (Kotlin)"),
        ],
        "csharp": [
            (None, "ASP.NET Core"),
            ("console", "Console app"),
        ],
        "cpp": [
            (None, "Restbed"),
        ],
        "php": [
            (None, "Laravel"),
            ("symfony", "Symfony"),
        ],
        "ruby": [
            (None, "Rails"),
            ("sinatra", "Sinatra"),
        ],
        "swift": [(None, "Vapor")],
        "zig": [(None, "std HTTP")],
        "dart": [(None, "Flutter")],
        "scala": [(None, "Play")],
    }
    return m[lang]


def prompt_language(term: Terminal) -> str:
    items = [(code, code.title()) for code in languages_ordered()]
    chosen = prompt_choice(term, "Язык", items)
    assert chosen is not None
    return chosen


def prompt_project_name(term: Terminal) -> str:
    name = prompt_line(term, "  имя проекта (папка)")
    while not name or "/" in name or "\\" in name or name.startswith("."):
        print(term.rgb_fg(239, 68, 68, "  укажите простое имя каталога без пути"))
        name = prompt_line(term, "  имя проекта (папка)")
    return name
