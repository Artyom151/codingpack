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


class JavaScriptNuxtMixin:
    def generate_javascript_nuxt(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "private": True,
            "scripts": {
                "dev": "nuxt dev",
                "build": "nuxt build",
                "start": "nuxt start",
                "generate": "nuxt generate"
            },
            "dependencies": {
                "nuxt": "^3.8.2",
                "vue": "^3.3.8",
                "axios": "^1.6.0"
            }
        }, indent=2))
        self._write_file("nuxt.config.ts", '''
    export default defineNuxtConfig({
    devtools: { enabled: true },
    ssr: true,
    nitro: {
        preset: 'node-server'
    },
    vite: {
        server: {
            proxy: {
                '/api': {
                    target: 'http://localhost:5000',
                    changeOrigin: true
                }
            }
        }
    }
    })
    ''')
        self._write_file("app.vue", '''
    <template>
    <div>
        <NuxtPage />
    </div>
    </template>
    ''')
        self._write_file("pages/index.vue", '''
    <template>
    <div class="container">
        <h1>Nuxt 3 App</h1>
        <p>{{ message }}</p>

        <div class="form">
            <input
                v-model="newItem"
                @keyup.enter="addItem"
                placeholder="Add new item"
            />
            <button @click="addItem">Add</button>
        </div>

        <ul>
            <li v-for="item in items" :key="item.id">
                {{ item.text }}
                <button @click="removeItem(item.id)">Delete</button>
            </li>
        </ul>
    </div>
    </template>

    <script setup>
    const message = ref('Loading...')
    const items = ref([])
    const newItem = ref('')

    onMounted(async () => {
    try {
        const { data } = await useFetch('/api/hello')
        message.value = data.value.message
    } catch (error) {
        message.value = 'Error connecting to server'
    }
    })

    const addItem = () => {
    if (newItem.value.trim()) {
        items.value.push({
            id: Date.now(),
            text: newItem.value
        })
        newItem.value = ''
    }
    }

    const removeItem = (id) => {
    items.value = items.value.filter(item => item.id !== id)
    }
    </script>

    <style scoped>
    .container {
    text-align: center;
    margin-top: 50px;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    h1 {
    color: #00c58e;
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
    background-color: #00c58e;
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
