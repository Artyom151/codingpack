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


class PythonTornadoMixin:
    def generate_python_tornado(self):
        self._write_file("app.py", f'''
    import tornado.ioloop
    import tornado.web
    import json
    from datetime import datetime

    items = []
    next_id = 1

    class MainHandler(tornado.web.RequestHandler):
    def get(self):
        self.write({{'message': 'Hello from Tornado!', 'project': '{self.project_name}'}})

    class HealthHandler(tornado.web.RequestHandler):
    def get(self):
        self.write({{'status': 'ok', 'timestamp': datetime.now().isoformat()}})

    class ItemsHandler(tornado.web.RequestHandler):
    def get(self):
        self.write(json.dumps(items))

    def post(self):
        global next_id
        data = json.loads(self.request.body)
        item = {{
            'id': next_id,
            'name': data.get('name'),
            'price': data.get('price', 0),
            'created_at': datetime.now().isoformat()
        }}
        items.append(item)
        next_id += 1
        self.set_status(201)
        self.write(json.dumps(item))

    class ItemHandler(tornado.web.RequestHandler):
    def get(self, item_id):
        item_id = int(item_id)
        item = next((i for i in items if i['id'] == item_id), None)
        if item:
            self.write(json.dumps(item))
        else:
            self.set_status(404)
            self.write({{'error': 'Not found'}})

    def delete(self, item_id):
        global items
        item_id = int(item_id)
        items = [i for i in items if i['id'] != item_id]
        self.write({{'message': 'Deleted'}})

    def make_app():
    return tornado.web.Application([
        (r"/", MainHandler),
        (r"/health", HealthHandler),
        (r"/items", ItemsHandler),
        (r"/items/(\\d+)", ItemHandler),
    ])

    if __name__ == "__main__":
    app = make_app()
    app.listen(8888)
    print("Server started on http://localhost:8888")
    tornado.ioloop.IOLoop.current().start()
    ''')
        self._write_file("requirements.txt", "tornado==6.4.0\n")
