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


class JavaScriptNextjsMixin:
    def generate_javascript_nextjs(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "private": True,
            "scripts": {
                "dev": "next dev",
                "build": "next build",
                "start": "next start",
                "lint": "next lint"
            },
            "dependencies": {
                "next": "14.0.4",
                "react": "^18.2.0",
                "react-dom": "^18.2.0",
                "axios": "^1.6.0"
            },
            "devDependencies": {
                "eslint": "^8.55.0",
                "eslint-config-next": "14.0.4"
            }
        }, indent=2))
        self._write_file("next.config.js", '''
    /** @type {import('next').NextConfig} */
    const nextConfig = {
    reactStrictMode: true,
    async rewrites() {
        return [
            {
                source: '/api/:path*',
                destination: 'http://localhost:5000/api/:path*'
            }
        ];
    }
    };

    module.exports = nextConfig;
    ''')
        self._write_file("pages/_app.js", '''
    import '../styles/globals.css'

    function MyApp({ Component, pageProps }) {
    return <Component {...pageProps} />
    }

    export default MyApp
    ''')
        self._write_file("pages/index.js", '''
    import { useState, useEffect } from 'react'
    import Head from 'next/head'
    import styles from '../styles/Home.module.css'

    export default function Home() {
    const [message, setMessage] = useState('Loading...')
    const [items, setItems] = useState([])
    const [newItem, setNewItem] = useState('')

    useEffect(() => {
        fetch('/api/hello')
            .then(res => res.json())
            .then(data => setMessage(data.message))
            .catch(err => setMessage('Error connecting to server'))
    }, [])

    const addItem = () => {
        if (newItem.trim()) {
            setItems([...items, { id: Date.now(), text: newItem }])
            setNewItem('')
        }
    }

    return (
        <div className={styles.container}>
            <Head>
                <title>Next.js App</title>
            </Head>

            <main className={styles.main}>
                <h1 className={styles.title}>Next.js App</h1>
                <p className={styles.description}>{message}</p>

                <div className={styles.inputGroup}>
                    <input
                        type="text"
                        value={newItem}
                        onChange={(e) => setNewItem(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && addItem()}
                        placeholder="Add a new item"
                    />
                    <button onClick={addItem}>Add</button>
                </div>

                <ul className={styles.list}>
                    {items.map(item => (
                        <li key={item.id}>
                            {item.text}
                            <button onClick={() => setItems(items.filter(i => i.id !== item.id))}>
                                Delete
                            </button>
                        </li>
                    ))}
                </ul>
            </main>
        </div>
    )
    }
    ''')
        self._write_file("styles/globals.css", '''
    html,
    body {
    padding: 0;
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Oxygen,
        Ubuntu, Cantarell, Fira Sans, Droid Sans, Helvetica Neue, sans-serif;
    }

    * {
    box-sizing: border-box;
    }
    ''')
        self._write_file("styles/Home.module.css", '''
    .container {
    min-height: 100vh;
    padding: 0 0.5rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    }

    .main {
    padding: 5rem 0;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    }

    .title {
    margin: 0;
    line-height: 1.15;
    font-size: 4rem;
    color: #0070f3;
    }

    .description {
    text-align: center;
    line-height: 1.5;
    font-size: 1.5rem;
    }

    .inputGroup {
    margin: 2rem 0;
    }

    .inputGroup input {
    padding: 10px;
    font-size: 16px;
    margin-right: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    }

    .inputGroup button {
    padding: 10px 20px;
    font-size: 16px;
    cursor: pointer;
    background-color: #0070f3;
    color: white;
    border: none;
    border-radius: 4px;
    }

    .list {
    list-style: none;
    padding: 0;
    }

    .list li {
    padding: 10px;
    margin: 5px 0;
    background-color: #f5f5f5;
    border-radius: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    min-width: 300px;
    }

    .list li button {
    margin-left: 10px;
    padding: 5px 10px;
    background-color: #ff4444;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    }
    ''')
