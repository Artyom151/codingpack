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


class JavaScriptVueMixin:
    def generate_javascript_vue(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "vue": "^3.3.8",
                "axios": "^1.6.0",
                "vue-router": "^4.2.5"
            },
            "devDependencies": {
                "@vitejs/plugin-vue": "^4.5.0",
                "vite": "^5.0.0"
            }
        }, indent=2))
        self._write_file("vite.config.js", '''
    import { defineConfig } from 'vite'
    import vue from '@vitejs/plugin-vue'

    export default defineConfig({
    plugins: [vue()],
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
    <title>Vue App</title>
    </head>
    <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
    </body>
    </html>
    ''')
        self._write_file("src/main.js", '''
    import { createApp } from 'vue'
    import App from './App.vue'
    import './style.css'

    createApp(App).mount('#app')
    ''')
        self._write_file("src/style.css", '''
    * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    }

    body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    }
    ''')
        self._write_file("src/App.vue", '''
    <template>
    <div id="app">
        <h1>Vue 3 App</h1>
        <p>{{ message }}</p>
        <div class="todo-form">
            <input
                v-model="newTodo"
                @keyup.enter="addTodo"
                placeholder="Add a new todo"
            />
            <button @click="addTodo">Add</button>
        </div>
        <ul>
            <li v-for="todo in todos" :key="todo.id">
                {{ todo.text }}
                <button @click="removeTodo(todo.id)">Delete</button>
            </li>
        </ul>
    </div>
    </template>

    <script>
    import { ref, onMounted } from 'vue'
    import axios from 'axios'

    export default {
    name: 'App',
    setup() {
        const message = ref('Loading...')
        const todos = ref([])
        const newTodo = ref('')

        onMounted(async () => {
            try {
                const response = await axios.get('/api/hello')
                message.value = response.data.message
            } catch (error) {
                message.value = 'Error connecting to server'
            }
        })

        const addTodo = () => {
            if (newTodo.value.trim()) {
                todos.value.push({
                    id: Date.now(),
                    text: newTodo.value
                })
                newTodo.value = ''
            }
        }

        const removeTodo = (id) => {
            todos.value = todos.value.filter(todo => todo.id !== id)
        }

        return {
            message,
            todos,
            newTodo,
            addTodo,
            removeTodo
        }
    }
    }
    </script>

    <style scoped>
    #app {
    text-align: center;
    margin-top: 50px;
    }

    h1 {
    color: #42b983;
    }

    .todo-form {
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
    background-color: #42b983;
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
