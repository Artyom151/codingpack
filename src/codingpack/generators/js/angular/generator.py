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


class JavaScriptAngularMixin:
    def generate_javascript_angular(self):
        self._write_file("package.json", json.dumps({
            "name": self.project_name,
            "version": "1.0.0",
            "scripts": {
                "ng": "ng",
                "start": "ng serve",
                "build": "ng build",
                "test": "ng test"
            },
            "private": True,
            "dependencies": {
                "@angular/animations": "^17.0.0",
                "@angular/common": "^17.0.0",
                "@angular/compiler": "^17.0.0",
                "@angular/core": "^17.0.0",
                "@angular/forms": "^17.0.0",
                "@angular/platform-browser": "^17.0.0",
                "@angular/platform-browser-dynamic": "^17.0.0",
                "@angular/router": "^17.0.0",
                "rxjs": "~7.8.0",
                "tslib": "^2.3.0",
                "zone.js": "~0.14.0"
            },
            "devDependencies": {
                "@angular-devkit/build-angular": "^17.0.0",
                "@angular/cli": "^17.0.0",
                "@angular/compiler-cli": "^17.0.0",
                "typescript": "~5.2.2"
            }
        }, indent=2))
        self._write_file("angular.json", json.dumps({
            "$schema": "./node_modules/@angular/cli/lib/config/schema.json",
            "version": 1,
            "newProjectRoot": "projects",
            "projects": {
                self.project_name: {
                    "projectType": "application",
                    "schematics": {},
                    "root": "",
                    "sourceRoot": "src",
                    "prefix": "app",
                    "architect": {
                        "build": {
                            "builder": "@angular-devkit/build-angular:browser",
                            "options": {
                                "outputPath": "dist",
                                "index": "src/index.html",
                                "main": "src/main.ts",
                                "polyfills": ["zone.js"],
                                "tsConfig": "tsconfig.app.json",
                                "assets": ["src/assets"],
                                "styles": ["src/styles.css"],
                                "scripts": []
                            }
                        },
                        "serve": {
                            "builder": "@angular-devkit/build-angular:dev-server",
                            "options": {
                                "browserTarget": f"{self.project_name}:build"
                            }
                        }
                    }
                }
            }
        }, indent=2))
        self._write_file("tsconfig.json", json.dumps({
            "compileOnSave": False,
            "compilerOptions": {
                "outDir": "./dist/out-tsc",
                "strict": True,
                "noImplicitOverride": True,
                "noPropertyAccessFromIndexSignature": True,
                "noImplicitReturns": True,
                "noFallthroughCasesInSwitch": True,
                "skipLibCheck": True,
                "esModuleInterop": True,
                "sourceMap": True,
                "declaration": False,
                "experimentalDecorators": True,
                "moduleResolution": "node",
                "importHelpers": True,
                "target": "ES2022",
                "module": "ES2022",
                "lib": ["ES2022", "dom"]
            },
            "angularCompilerOptions": {
                "enableI18nLegacyMessageIdFormat": False,
                "strictInjectionParameters": True,
                "strictInputAccessModifiers": True,
                "strictTemplates": True
            }
        }, indent=2))
        self._write_file("tsconfig.app.json", json.dumps({
            "extends": "./tsconfig.json",
            "compilerOptions": {"outDir": "./out-tsc/app", "types": []},
            "include": ["src/**/*.ts"],
        }, indent=2))
        self._write_file("src/assets/.gitkeep", "")
        self._write_file("src/index.html", '''
    <!doctype html>
    <html lang="en">
    <head>
    <meta charset="utf-8">
    <title>AngularApp</title>
    <base href="/">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    </head>
    <body>
    <app-root></app-root>
    </body>
    </html>
    ''')
        self._write_file("src/styles.css", '''
    /* Global styles */
    * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    }

    body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    ''')
        self._write_file("src/main.ts", '''
    import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';
    import { AppModule } from './app/app.module';

    platformBrowserDynamic().bootstrapModule(AppModule)
    .catch(err => console.error(err));
    ''')
        self._write_file("src/app/app.module.ts", '''
    import { NgModule } from '@angular/core';
    import { BrowserModule } from '@angular/platform-browser';
    import { FormsModule } from '@angular/forms';
    import { HttpClientModule } from '@angular/common/http';
    import { AppComponent } from './app.component';

    @NgModule({
    declarations: [AppComponent],
    imports: [BrowserModule, FormsModule, HttpClientModule],
    providers: [],
    bootstrap: [AppComponent]
    })
    export class AppModule { }
    ''')
        self._write_file("src/app/app.component.ts", '''
    import { Component, OnInit } from '@angular/core';
    import { HttpClient } from '@angular/common/http';

    @Component({
    selector: 'app-root',
    templateUrl: './app.component.html',
    styleUrls: ['./app.component.css']
    })
    export class AppComponent implements OnInit {
    message = 'Loading...';
    newItem = '';
    items: any[] = [];

    constructor(private http: HttpClient) {}

    ngOnInit() {
        this.http.get<any>('/api/hello').subscribe({
            next: (data) => this.message = data.message,
            error: () => this.message = 'Error connecting to server'
        });
    }

    addItem() {
        if (this.newItem.trim()) {
            this.items.push({ id: Date.now(), name: this.newItem });
            this.newItem = '';
        }
    }

    removeItem(id: number) {
        this.items = this.items.filter(item => item.id !== id);
    }
    }
    ''')
        self._write_file("src/app/app.component.html", '''
    <div class="container">
    <h1>Angular App</h1>
    <p>{{ message }}</p>

    <div class="input-group">
        <input
            [(ngModel)]="newItem"
            (keyup.enter)="addItem()"
            placeholder="Add new item"
        />
        <button (click)="addItem()">Add</button>
    </div>

    <ul>
        <li *ngFor="let item of items">
            {{ item.name }}
            <button (click)="removeItem(item.id)">Delete</button>
        </li>
    </ul>
    </div>
    ''')
        self._write_file("src/app/app.component.css", '''
    .container {
    text-align: center;
    margin-top: 50px;
    }

    h1 {
    color: #dd0031;
    }

    .input-group {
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
    background-color: #dd0031;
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
    background-color: #999;
    }
    ''')
        self._write_file("proxy.conf.json", json.dumps({
            "/api": {
                "target": "http://localhost:5000",
                "secure": False,
                "changeOrigin": True
            }
        }, indent=2))
