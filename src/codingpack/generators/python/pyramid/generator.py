import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class PythonPyramidMixin:
    def generate_python_pyramid(self):
        self._write_file("development.ini", f'''
    [app:main]
    use = egg:{self.project_name}
    pyramid.reload_templates = true
    pyramid.debug_authorization = false
    pyramid.debug_notfound = false
    pyramid.debug_routematch = false
    pyramid.default_locale_name = en

    [server:main]
    use = egg:waitress#main
    host = 0.0.0.0
    port = 6543

    [loggers]
    keys = root

    [handlers]
    keys = console

    [formatters]
    keys = generic

    [logger_root]
    level = INFO
    handlers = console

    [handler_console]
    class = StreamHandler
    args = (sys.stderr,)
    level = NOTSET
    formatter = generic

    [formatter_generic]
    format = %(asctime)s %(levelname)-5.5s [%(name)s][%(threadName)s] %(message)s
    ''')
        self._write_file("setup.py", f'''
    from setuptools import setup

    requires = [
    'pyramid',
    'waitress',
    ]

    setup(
    name='{self.project_name}',
    install_requires=requires,
    entry_points={{
        'paste.app_factory': [
            'main = {self.project_name}:main'
        ],
    }},
    )
    ''')
        self._write_file(f"{self.project_name}/__init__.py", f'''
    from pyramid.config import Configurator
    from pyramid.response import Response

    def hello_world(request):
    return Response('Hello from Pyramid!')

    def main(global_config, **settings):
    config = Configurator(settings=settings)
    config.add_route('home', '/')
    config.add_view(hello_world, route_name='home')
    config.scan()
    return config.make_wsgi_app()
    ''')
