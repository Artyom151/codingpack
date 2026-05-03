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


class JavaScriptNodeMixin:
    def generate_javascript_node(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "description": "Node.js project",
            "main": "index.js",
            "scripts": {
                "start": "node index.js",
                "dev": "nodemon index.js"
            },
            "dependencies": {
                "express": "^4.18.2",
                "dotenv": "^16.3.1",
                "cors": "^2.8.5",
                "helmet": "^7.1.0",
                "morgan": "^1.10.0"
            },
            "devDependencies": {
                "nodemon": "^3.0.1"
            }
        }, indent=2))
        self._write_file("index.js", '''
    const express = require('express');
    const cors = require('cors');
    const helmet = require('helmet');
    const morgan = require('morgan');
    const dotenv = require('dotenv');

    dotenv.config();

    const app = express();
    const PORT = process.env.PORT || 3000;

    app.use(helmet());
    app.use(cors());
    app.use(morgan('combined'));
    app.use(express.json());
    app.use(express.urlencoded({ extended: true }));

    let items = [];
    let nextId = 1;

    app.get('/', (req, res) => {
    res.json({ message: 'Hello from Node.js!', project: process.env.PROJECT_NAME || 'NodeApp' });
    });

    app.get('/health', (req, res) => {
    res.json({ status: 'OK', timestamp: new Date().toISOString() });
    });

    app.get('/api/items', (req, res) => {
    res.json(items);
    });

    app.get('/api/items/:id', (req, res) => {
    const item = items.find(i => i.id === parseInt(req.params.id));
    if (!item) return res.status(404).json({ error: 'Item not found' });
    res.json(item);
    });

    app.post('/api/items', (req, res) => {
    const { name, price } = req.body;
    if (!name) return res.status(400).json({ error: 'Name is required' });

    const item = {
        id: nextId++,
        name,
        price: price || 0,
        createdAt: new Date().toISOString()
    };
    items.push(item);
    res.status(201).json(item);
    });

    app.put('/api/items/:id', (req, res) => {
    const id = parseInt(req.params.id);
    const item = items.find(i => i.id === id);
    if (!item) return res.status(404).json({ error: 'Item not found' });

    item.name = req.body.name || item.name;
    item.price = req.body.price !== undefined ? req.body.price : item.price;
    res.json(item);
    });

    app.delete('/api/items/:id', (req, res) => {
    const id = parseInt(req.params.id);
    items = items.filter(i => i.id !== id);
    res.json({ message: 'Item deleted' });
    });

    app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
    });
    ''')
        self._write_file(".env", "PORT=3000\nPROJECT_NAME=NodeApp\nNODE_ENV=development\n")
