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


class TypeScriptReactMixin:
    def generate_typescript_react(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "private": True,
            "dependencies": {
                "react": "^18.2.0",
                "react-dom": "^18.2.0",
                "react-scripts": "5.0.1",
                "@types/react": "^18.2.0",
                "@types/react-dom": "^18.2.0",
                "typescript": "^5.3.0",
                "axios": "^1.6.0"
            },
            "scripts": {
                "start": "react-scripts start",
                "build": "react-scripts build",
                "test": "react-scripts test",
                "eject": "react-scripts eject"
            },
            "eslintConfig": {
                "extends": ["react-app"]
            },
            "browserslist": {
                "production": [">0.2%", "not dead", "not op_mini all"],
                "development": ["last 1 chrome version", "last 1 firefox version", "last 1 safari version"]
            }
        }, indent=2))
        self._write_file("tsconfig.json", json.dumps({
            "compilerOptions": {
                "target": "es5",
                "lib": ["dom", "dom.iterable", "esnext"],
                "allowJs": True,
                "skipLibCheck": True,
                "esModuleInterop": True,
                "allowSyntheticDefaultImports": True,
                "strict": True,
                "forceConsistentCasingInFileNames": True,
                "noFallthroughCasesInSwitch": True,
                "module": "esnext",
                "moduleResolution": "node",
                "resolveJsonModule": True,
                "isolatedModules": True,
                "noEmit": True,
                "jsx": "react-jsx"
            },
            "include": ["src"]
        }, indent=2))
        self._write_file("src/index.tsx", '''
    import React from 'react';
    import ReactDOM from 'react-dom/client';
    import './index.css';
    import App from './App';

    const root = ReactDOM.createRoot(
    document.getElementById('root') as HTMLElement
    );
    root.render(
    <React.StrictMode>
        <App />
    </React.StrictMode>
    );
    ''')
        self._write_file("src/index.css", '''
    body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
        'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    }
    ''')
        self._write_file("src/App.tsx", '''
    import React, { useState, useEffect } from 'react';
    import './App.css';

    interface Item {
    id: number;
    name: string;
    }

    const App: React.FC = () => {
    const [message, setMessage] = useState<string>('Loading...');
    const [items, setItems] = useState<Item[]>([]);
    const [newItem, setNewItem] = useState<string>('');

    useEffect(() => {
        fetch('/api/hello')
            .then(res => res.json())
            .then(data => setMessage(data.message))
            .catch(() => setMessage('Error connecting to server'));
    }, []);

    const addItem = (): void => {
        if (newItem.trim()) {
            setItems([...items, { id: Date.now(), name: newItem }]);
            setNewItem('');
        }
    };

    const removeItem = (id: number): void => {
        setItems(items.filter(item => item.id !== id));
    };

    return (
        <div className="App">
            <header className="App-header">
                <h1>TypeScript React App</h1>
                <p>{message}</p>
                <div>
                    <input
                        type="text"
                        value={newItem}
                        onChange={(e) => setNewItem(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && addItem()}
                        placeholder="Enter item"
                    />
                    <button onClick={addItem}>Add</button>
                </div>
                <ul>
                    {items.map(item => (
                        <li key={item.id}>
                            {item.name}
                            <button onClick={() => removeItem(item.id)}>Delete</button>
                        </li>
                    ))}
                </ul>
            </header>
        </div>
    );
    };

    export default App;
    ''')
        self._write_file("src/App.css", '''
    .App {
    text-align: center;
    }

    .App-header {
    background-color: #282c34;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-size: calc(10px + 2vmin);
    color: white;
    }

    input {
    padding: 10px;
    font-size: 16px;
    margin: 10px;
    }

    button {
    padding: 10px 20px;
    font-size: 16px;
    cursor: pointer;
    background-color: #61dafb;
    border: none;
    border-radius: 4px;
    }

    ul {
    list-style: none;
    padding: 0;
    }

    li {
    margin: 10px 0;
    }

    li button {
    margin-left: 10px;
    background-color: #ff6b6b;
    color: white;
    }
    ''')
