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


class GoSimpleMixin:
    def generate_go_simple(self):
        self._write_file("main.go", f'''
    package main

    import (
    "encoding/json"
    "fmt"
    "log"
    "net/http"
    "strconv"
    "sync"
    "time"
    )

    type Item struct {{
    ID        int       `json:"id"`
    Name      string    `json:"name"`
    Price     float64   `json:"price"`
    CreatedAt time.Time `json:"createdAt"`
    }}

    var (
    items   = make([]Item, 0)
    nextID  = 1
    mu      sync.Mutex
    )

    func main() {{
    http.HandleFunc("/", homeHandler)
    http.HandleFunc("/health", healthHandler)
    http.HandleFunc("/api/items", itemsHandler)
    http.HandleFunc("/api/items/", itemHandler)

    port := ":8080"
    fmt.Printf("Server starting on http://localhost%s\\n", port)
    log.Fatal(http.ListenAndServe(port, nil))
    }}

    func homeHandler(w http.ResponseWriter, r *http.Request) {{
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(map[string]string{{
        "message": "Hello from Go!",
        "project": "{self.project_name}",
    }})
    }}

    func healthHandler(w http.ResponseWriter, r *http.Request) {{
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(map[string]interface{{}}{{
        "status":    "ok",
        "timestamp": time.Now().ISOString(),
    }})
    }}

    func itemsHandler(w http.ResponseWriter, r *http.Request) {{
    w.Header().Set("Content-Type", "application/json")

    switch r.Method {{
    case http.MethodGet:
        mu.Lock()
        defer mu.Unlock()
        json.NewEncoder(w).Encode(items)

    case http.MethodPost:
        var newItem Item
        if err := json.NewDecoder(r.Body).Decode(&newItem); err != nil {{
            http.Error(w, "Invalid request body", http.StatusBadRequest)
            return
        }}

        mu.Lock()
        newItem.ID = nextID
        newItem.CreatedAt = time.Now()
        items = append(items, newItem)
        nextID++
        mu.Unlock()

        w.WriteHeader(http.StatusCreated)
        json.NewEncoder(w).Encode(newItem)

    default:
        http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
    }}
    }}

    func itemHandler(w http.ResponseWriter, r *http.Request) {{
    w.Header().Set("Content-Type", "application/json")
    idStr := r.URL.Path[len("/api/items/"):]
    id, err := strconv.Atoi(idStr)
    if err != nil {{
        http.Error(w, "Invalid ID", http.StatusBadRequest)
        return
    }}

    switch r.Method {{
    case http.MethodGet:
        mu.Lock()
        defer mu.Unlock()
        for _, item := range items {{
            if item.ID == id {{
                json.NewEncoder(w).Encode(item)
                return
            }}
        }}
        http.Error(w, "Item not found", http.StatusNotFound)

    case http.MethodPut:
        var updatedItem Item
        if err := json.NewDecoder(r.Body).Decode(&updatedItem); err != nil {{
            http.Error(w, "Invalid request body", http.StatusBadRequest)
            return
        }}

        mu.Lock()
        defer mu.Unlock()
        for i, item := range items {{
            if item.ID == id {{
                updatedItem.ID = id
                updatedItem.CreatedAt = item.CreatedAt
                items[i] = updatedItem
                json.NewEncoder(w).Encode(updatedItem)
                return
            }}
        }}
        http.Error(w, "Item not found", http.StatusNotFound)

    case http.MethodDelete:
        mu.Lock()
        defer mu.Unlock()
        for i, item := range items {{
            if item.ID == id {{
                items = append(items[:i], items[i+1:]...)
                json.NewEncoder(w).Encode(map[string]string{{"message": "Item deleted"}})
                return
            }}
        }}
        http.Error(w, "Item not found", http.StatusNotFound)

    default:
        http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
    }}
    }}
    ''')
        self._write_file("go.mod", f"module {self.project_name}\n\ngo 1.21\n")
