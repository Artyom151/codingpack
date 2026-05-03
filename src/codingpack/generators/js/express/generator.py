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


class JavaScriptExpressMixin:
    def generate_javascript_express(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "main": "server.js",
            "scripts": {
                "start": "node server.js",
                "dev": "nodemon server.js"
            },
            "dependencies": {
                "express": "^4.18.2",
                "express-session": "^1.17.3",
                "body-parser": "^1.20.2",
                "cookie-parser": "^1.4.6"
            }
        }, indent=2))
        self._write_file("server.js", '''
    const express = require('express');
    const session = require('express-session');
    const bodyParser = require('body-parser');
    const cookieParser = require('cookie-parser');

    const app = express();
    const PORT = 3000;

    app.use(bodyParser.json());
    app.use(bodyParser.urlencoded({ extended: true }));
    app.use(cookieParser());
    app.use(session({
    secret: 'your-secret-key',
    resave: false,
    saveUninitialized: true
    }));

    app.get('/', (req, res) => {
    res.send('Hello from Express!');
    });

    app.get('/api/users', (req, res) => {
    res.json({ users: ['Alice', 'Bob', 'Charlie'] });
    });

    app.post('/api/users', (req, res) => {
    const { name } = req.body;
    res.json({ message: `User ${name} created` });
    });

    app.listen(PORT, () => {
    console.log(`Express server running on port ${PORT}`);
    });
    ''')
