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


class TypeScriptNodeMixin:
    def generate_typescript_node(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "main": "dist/index.js",
            "scripts": {
                "build": "tsc",
                "start": "node dist/index.js",
                "dev": "ts-node src/index.ts",
                "watch": "tsc --watch"
            },
            "dependencies": {
                "express": "^4.18.2",
                "dotenv": "^16.3.1"
            },
            "devDependencies": {
                "@types/express": "^4.17.21",
                "@types/node": "^20.10.0",
                "typescript": "^5.3.0",
                "ts-node": "^10.9.2"
            }
        }, indent=2))
        self._write_file("tsconfig.json", json.dumps({
            "compilerOptions": {
                "target": "ES2020",
                "module": "commonjs",
                "lib": ["ES2020"],
                "outDir": "./dist",
                "rootDir": "./src",
                "strict": True,
                "esModuleInterop": True,
                "skipLibCheck": True,
                "forceConsistentCasingInFileNames": True,
                "resolveJsonModule": True,
                "moduleResolution": "node"
            },
            "include": ["src/**/*"],
            "exclude": ["node_modules", "dist"]
        }, indent=2))
        self._write_file("src/index.ts", '''
    import express, { Request, Response } from 'express';
    import dotenv from 'dotenv';

    dotenv.config();

    const app = express();
    const PORT = process.env.PORT || 3000;

    app.use(express.json());
    app.use(express.urlencoded({ extended: true }));

    interface Item {
    id: number;
    name: string;
    price: number;
    }

    let items: Item[] = [];
    let nextId = 1;

    app.get('/', (req: Request, res: Response) => {
    res.json({ message: 'Hello from TypeScript!', project: process.env.PROJECT_NAME });
    });

    app.get('/health', (req: Request, res: Response) => {
    res.json({ status: 'OK', timestamp: new Date().toISOString() });
    });

    app.get('/api/items', (req: Request, res: Response) => {
    res.json(items);
    });

    app.get('/api/items/:id', (req: Request, res: Response) => {
    const id = parseInt(req.params.id);
    const item = items.find(i => i.id === id);
    if (!item) {
        return res.status(404).json({ error: 'Item not found' });
    }
    res.json(item);
    });

    app.post('/api/items', (req: Request, res: Response) => {
    const { name, price } = req.body;
    if (!name) {
        return res.status(400).json({ error: 'Name is required' });
    }

    const item: Item = {
        id: nextId++,
        name,
        price: price || 0
    };
    items.push(item);
    res.status(201).json(item);
    });

    app.put('/api/items/:id', (req: Request, res: Response) => {
    const id = parseInt(req.params.id);
    const item = items.find(i => i.id === id);
    if (!item) {
        return res.status(404).json({ error: 'Item not found' });
    }

    item.name = req.body.name || item.name;
    item.price = req.body.price !== undefined ? req.body.price : item.price;
    res.json(item);
    });

    app.delete('/api/items/:id', (req: Request, res: Response) => {
    const id = parseInt(req.params.id);
    items = items.filter(i => i.id !== id);
    res.json({ message: 'Item deleted' });
    });

    app.listen(PORT, () => {
    console.log(`TypeScript server running on port ${PORT}`);
    });
    ''')
        self._write_file(".env", "PORT=3000\nPROJECT_NAME=TypeScriptApp\n")
