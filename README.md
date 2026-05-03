<div align="center">

# Coding Pack

**Генератор шаблонов проектов для множества языков и фреймворков.**

[![GitHub](https://img.shields.io/badge/GitHub-Artyom151-181717?style=for-the-badge&logo=github)](https://github.com/Artyom151)
[![Python](https://img.shields.io/badge/python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)](LICENSE)

[![Repo](https://img.shields.io/badge/repository-codingpack-blue?style=flat-square)](https://github.com/Artyom151/codingpack)
[![Packaging](https://img.shields.io/badge/packaging-setuptools-555?style=flat-square)](https://setuptools.pypa.io/)
[![CLI](https://img.shields.io/badge/CLI-codingpack-success?style=flat-square)](setup.py)
[![Docs](https://img.shields.io/badge/docs-README-blueviolet?style=flat-square)](README.md)

Автор: [**Artyom151**](https://github.com/Artyom151)

</div>

---

## Содержание

- [О проекте](#о-проекте)
- [Возможности](#возможности)
- [Требования](#требования)
- [Установка](#установка)
- [Создание проекта](#создание-проекта)
- [Справочник CLI](#справочник-cli)
- [Языки и фреймворки](#языки-и-фреймворки)
- [Флаг `--build`](#флаг---build)
- [Использование как библиотеки](#использование-как-библиотеки)
- [Структура репозитория](#структура-репозитория)
- [Частые вопросы](#частые-вопросы)

---

## О проекте

**Coding Pack** — утилита командной строки и Python-библиотека: по имени проекта, языку и (опционально) фреймворку создаётся дерево файлов с минимальным рабочим приложением (часто с простым REST или заготовкой под выбранный стек). После генерации в терминале выводятся подсказки «что делать дальше».

```mermaid
flowchart LR
    CLI["codingpack / main.py"] --> PG["ProjectGenerator"]
    PG --> FS["Шаблоны на диске"]
    FS --> NB{"флаг --build?"}
    NB -->|да| PB["ProjectBuilder"]
    NB -->|нет| HINT["Подсказки Next steps"]
    PB --> HINT
```

---

## Возможности

| Область | Описание |
|--------|-----------|
| **Языки** | Python, JavaScript, TypeScript, Go, Rust, Java, Kotlin, C#, C++, PHP, Ruby, Swift, Zig, Dart, Scala |
| **Фреймворки** | От простых шаблонов до Django, NestJS, Flutter, Axum, Spring Boot и др. ([полная таблица](#языки-и-фреймворки)) |
| **CLI** | Команда `codingpack` после установки или запуск через `main.py` без установки |
| **Опциональная сборка** | Флаг `-b` / `--build` запускает типичные команды сборки для стека (если установлены соответствующие инструменты) |

---

## Требования

- **Python** 3.8 или новее (для установки и запуска Coding Pack).
- Для **генерируемых** проектов нужны свои инструменты: Node/npm, Go, Rust, JDK, Flutter и т.д. — в зависимости от выбранного языка и фреймворка.

---

## Установка

Репозиторий: [github.com/Artyom151/codingpack](https://github.com/Artyom151/codingpack).

### 1. Клонирование репозитория

```bash
git clone https://github.com/Artyom151/codingpack.git
cd codingpack
```

Если репозиторий ещё не создан на GitHub: **New repository** → имя `codingpack`, затем `git remote add origin …` и первый push.

### 2. Виртуальное окружение (рекомендуется)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

На Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Установка пакета в режиме разработки

Из корня репозитория:

```bash
pip install -U pip setuptools wheel
pip install -e .
```

После этого в активированном окружении доступна команда:

```bash
codingpack --help
```

### Запуск без установки (`pip install`)

Из корня репозитория:

```bash
python main.py --help
```

Скрипт `main.py` добавляет каталог `src` в `sys.path`, поэтому отдельная установка не обязательна для пробного запуска.

---

## Создание проекта

### Интерактивный режим

Запуск **без аргументов** открывает ASCII-баннер с градиентами и пошаговые меню (имя проекта, язык, фреймворк, каталог, опциональная сборка):

```bash
codingpack
```

Цвет отключается так: `codingpack --no-color` или переменная окружения `NO_COLOR`.

### Командная строка

Общая форма:

```bash
codingpack <ИМЯ_ПРОЕКТА> -l <ЯЗЫК> [-f <ФРЕЙМВОРК>] [-p <БАЗОВЫЙ_КАТАЛОГ>] [-b]
```

- **`<ИМЯ_ПРОЕКТА>`** — имя каталога проекта (обязательный позиционный аргумент).
- **`-l` / `--language`** — язык из фиксированного списка (обязательно).
- **`-f` / `--framework`** — фреймворк; если не указан, используется вариант по умолчанию для языка (см. таблицу ниже).
- **`-p` / `--path`** — родительский каталог, куда будет создан `<ИМЯ_ПРОЕКТА>` (по умолчанию текущая директория `.`).
- **`-b` / `--build`** — после генерации попытаться собрать проект подходящими командами.

### Примеры

Простой Python-проект в текущей папке:

```bash
codingpack myapp -l python
```

Каталог проекта будет `./myapp`.

Django:

```bash
codingpack shop -l python -f django -p ~/projects
```

Путь проекта: `~/projects/shop`.

TypeScript + NestJS и попытка сборки:

```bash
codingpack api -l typescript -f nestjs -b
```

Flutter:

```bash
codingpack mobile -l dart -p ./mobile-apps
```

После успешной генерации Coding Pack выводит блок **Next steps** с типичными командами для выбранного стека.

---

## Справочник CLI

```
usage: codingpack [-h] -l {python,javascript,typescript,go,rust,java,kotlin,csharp,cpp,php,ruby,swift,zig,dart,scala}
                  [-f FRAMEWORK] [-p PATH] [-b]
                  name

positional arguments:
  name                  имя проекта (имя каталога)

options:
  -h, --help            справка
  --no-color            без ANSI / градиентов
  -l, --language        язык (если не указан — интерактивное меню)
  -f, --framework       фреймворк (необязательно)
  -p, --path            базовый путь для создания каталога проекта (по умолчанию .)
  -b, --build           выполнить сборку после генерации
```

---

## Языки и фреймворки

Комбинация `(language, framework)` должна совпадать с одной из строк ниже. Символ **—** означает «фреймворк не передаётся» (`-f` не указывается).

| Язык (`-l`) | Значение `-f` | Примечание |
|-------------|----------------|------------|
| `python` | *(не указывать)* | Простой шаблон (`main.py`, `requirements.txt`) |
| `python` | `django` | Django + REST заготовки |
| `python` | `flask` | Flask |
| `python` | `fastapi` | FastAPI |
| `python` | `aiohttp` | aiohttp |
| `python` | `pyramid` | Pyramid |
| `python` | `tornado` | Tornado |
| `javascript` | *(не указывать)* | Node.js |
| `javascript` | `express` | Express |
| `javascript` | `react` | React |
| `javascript` | `vue` | Vue |
| `javascript` | `angular` | Angular |
| `javascript` | `nextjs` | Next.js |
| `javascript` | `nuxt` | Nuxt |
| `javascript` | `svelte` | Svelte |
| `typescript` | *(не указывать)* | Node + TypeScript |
| `typescript` | `react` | React + TS |
| `typescript` | `angular` | Angular |
| `typescript` | `nestjs` | NestJS |
| `go` | *(не указывать)* | Стандартная библиотека net/http |
| `go` | `gin` | Gin |
| `go` | `echo` | Echo |
| `rust` | *(не указывать)* | Axum |
| `rust` | `actix` | Actix |
| `java` | *(не указывать)* | Spring Boot |
| `java` | `micronaut` | Micronaut |
| `kotlin` | *(не указывать)* | Spring Boot (Kotlin) |
| `csharp` | *(не указывать)* | ASP.NET Core |
| `csharp` | `console` | Консольное приложение |
| `cpp` | *(не указывать)* | Restbed |
| `php` | *(не указывать)* | Laravel |
| `php` | `symfony` | Symfony |
| `ruby` | *(не указывать)* | Ruby on Rails |
| `ruby` | `sinatra` | Sinatra |
| `swift` | *(не указывать)* | Vapor |
| `zig` | *(не указывать)* | HTTP-сервер на Zig |
| `dart` | *(не указывать)* | Flutter |
| `scala` | *(не указывать)* | Play Framework |

При неверной паре язык + фреймворк утилита завершится с сообщением об ошибке.

---

## Флаг `--build`

При указании `-b` после создания файлов вызывается логика **ProjectBuilder**: для разных стеков выполняются типичные команды (`pip install`, `npm install`, `cargo build`, `dotnet build`, и т.д.).  

Успех сборки зависит от того, установлены ли **соответствующие компиляторы и менеджеры пакетов** и доступны ли они в `PATH`. Сообщения о предупреждениях не всегда означают полный провал генерации файлов — проверьте вывод команд в каталоге проекта.

---

## Использование как библиотеки

После `pip install -e .` (или при добавлении `src` в `PYTHONPATH`):

```python
from pathlib import Path
from codingpack import ProjectGenerator

gen = ProjectGenerator("demo", Path("./out/demo"))
gen.generate_python_fastapi()
```

Доступны те же методы `generate_*`, что использует CLI внутри карты соответствий.

Публичные символы верхнего уровня пакета см. в `codingpack/__init__.py`.

---

## Структура репозитория

```
codingpack/
├── LICENSE
├── .gitignore
├── main.py                 # вход без установки (добавляет src в sys.path)
├── setup.py                # метаданные пакета и console_scripts → codingpack
├── README.md
├── MANIFEST.in
└── src/
    └── codingpack/
        ├── __init__.py
        ├── cli.py                  # разбор аргументов и запуск генерации
        ├── colors.py
        ├── progress_bar.py
        ├── project_builder.py      # опциональная сборка после генерации
        ├── project_generator.py    # сборка класса из миксинов
        └── generators/
            ├── base.py             # базовый класс: пути и запись файлов
            ├── python/<fw>/generator.py
            ├── js/<fw>/generator.py
            ├── ts/<fw>/generator.py
            └── …                     # остальные языки и фреймворки
```

Каждый модуль `generator.py` задаёт один миксин с методом `generate_<язык>_<фреймворк>`.

---

## Частые вопросы

<details>
<summary><strong>Команда <code>codingpack</code> не найдена</strong></summary>

Убедитесь, что активировано виртуальное окружение, в которое выполняли `pip install -e .`, и что каталог `bin` (или `Scripts` на Windows) этого окружения есть в `PATH`. Либо запускайте из корня репозитория: `python main.py …`.
</details>

<details>
<summary><strong>Unsupported language/framework combination</strong></summary>

Проверьте таблицу [Языки и фреймворки](#языки-и-фреймворки): для некоторых языков значение по умолчанию соответствует отсутствию `-f`, для других нужно явно указать поддерживаемый фреймворк.
</details>

<details>
<summary><strong>Сборка с <code>-b</code> падает или выдаёт предупреждения</strong></summary>

Это ожидаемо, если в системе нет нужного toolchain (например, без установленного `flutter` сборка Flutter не пройдёт). Файлы проекта при этом уже созданы — можно собирать вручную из каталога проекта.
</details>

---

<div align="center">

**Coding Pack** — быстрый старт для экспериментов и прототипов на разных стеках.

</div>
