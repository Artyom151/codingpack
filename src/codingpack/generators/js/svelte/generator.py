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


class JavaScriptSvelteMixin:
    def generate_javascript_svelte(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "private": True,
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "svelte": "^4.2.8"
            },
            "devDependencies": {
                "@sveltejs/vite-plugin-svelte": "^3.0.1",
                "vite": "^5.0.0"
            }
        }, indent=2))
        self._write_file("vite.config.js", '''
    import { defineConfig } from 'vite'
    import { svelte } from '@sveltejs/vite-plugin-svelte'

    export default defineConfig({
    plugins: [svelte()],
    server: {
        port: 3000,
        proxy: {
            '/api': {
                target: 'http://localhost:5000',
                changeOrigin: true
            }
        }
    }
    })
    ''')
        self._write_file("index.html", '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Svelte App</title>
    </head>
    <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
    </body>
    </html>
    ''')
        self._write_file("src/main.js", '''
    import './app.css'
    import App from './App.svelte'

    const app = new App({
    target: document.getElementById('app')
    })

    export default app
    ''')
        self._write_file("src/app.css", '''
    * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    }

    body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    }
    ''')
        self._write_file("src/App.svelte", '''
    <script>
    import { onMount } from 'svelte';

    let message = 'Loading...';
    let items = [];
    let newItem = '';

    onMount(async () => {
        try {
            const response = await fetch('/api/hello');
            const data = await response.json();
            message = data.message;
        } catch (error) {
            message = 'Error connecting to server';
        }
    });

    function addItem() {
        if (newItem.trim()) {
            items = [...items, { id: Date.now(), text: newItem }];
            newItem = '';
        }
    }

    function removeItem(id) {
        items = items.filter(item => item.id !== id);
    }
    </script>

    <main>
    <h1>Svelte App</h1>
    <p>{message}</p>

    <div class="form">
        <input
            bind:value={newItem}
            on:keypress={(e) => e.key === 'Enter' && addItem()}
            placeholder="Add new item"
        />
        <button on:click={addItem}>Add</button>
    </div>

    <ul>
        {#each items as item}
            <li>
                {item.text}
                <button on:click={() => removeItem(item.id)}>Delete</button>
            </li>
        {/each}
    </ul>
    </main>

    <style>
    main {
        text-align: center;
        margin-top: 50px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    h1 {
        color: #ff3e00;
    }

    .form {
        margin: 20px 0;
    }

    input {
        padding: 10px;
        font-size: 16px;
        margin-right: 10px;
        border: 1px solid #ddd;
        border-radius: 4px;
    }

    button {
        padding: 10px 20px;
        font-size: 16px;
        cursor: pointer;
        background-color: #ff3e00;
        color: white;
        border: none;
        border-radius: 4px;
    }

    ul {
        list-style: none;
        padding: 0;
        max-width: 300px;
        margin: 0 auto;
    }

    li {
        padding: 10px;
        margin: 5px 0;
        background-color: #f5f5f5;
        border-radius: 4px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    li button {
        padding: 5px 10px;
        font-size: 12px;
        background-color: #ff6b6b;
    }
    </style>
    ''')
