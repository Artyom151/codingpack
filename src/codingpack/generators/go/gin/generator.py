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


class GoGinMixin:
    def generate_go_gin(self):
        self._write_file("main.go", f'''
    package main

    import (
    "net/http"
    "strconv"
    "sync"
    "time"
    "github.com/gin-gonic/gin"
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
    r := gin.Default()

    r.GET("/", func(c *gin.Context) {{
        c.JSON(http.StatusOK, gin.H{{
            "message": "Hello from Gin!",
            "project": "{self.project_name}",
        }})
    }})

    r.GET("/health", func(c *gin.Context) {{
        c.JSON(http.StatusOK, gin.H{{
            "status":    "ok",
            "timestamp": time.Now().ISOString(),
        }})
    }})

    r.GET("/api/items", func(c *gin.Context) {{
        mu.Lock()
        defer mu.Unlock()
        c.JSON(http.StatusOK, items)
    }})

    r.POST("/api/items", func(c *gin.Context) {{
        var newItem Item
        if err := c.BindJSON(&newItem); err != nil {{
            c.JSON(http.StatusBadRequest, gin.H{{"error": "Invalid request"}})
            return
        }}

        mu.Lock()
        newItem.ID = nextID
        newItem.CreatedAt = time.Now()
        items = append(items, newItem)
        nextID++
        mu.Unlock()

        c.JSON(http.StatusCreated, newItem)
    }})

    r.GET("/api/items/:id", func(c *gin.Context) {{
        id, _ := strconv.Atoi(c.Param("id"))

        mu.Lock()
        defer mu.Unlock()
        for _, item := range items {{
            if item.ID == id {{
                c.JSON(http.StatusOK, item)
                return
            }}
        }}
        c.JSON(http.StatusNotFound, gin.H{{"error": "Item not found"}})
    }})

    r.PUT("/api/items/:id", func(c *gin.Context) {{
        id, _ := strconv.Atoi(c.Param("id"))
        var updatedItem Item
        if err := c.BindJSON(&updatedItem); err != nil {{
            c.JSON(http.StatusBadRequest, gin.H{{"error": "Invalid request"}})
            return
        }}

        mu.Lock()
        defer mu.Unlock()
        for i, item := range items {{
            if item.ID == id {{
                updatedItem.ID = id
                updatedItem.CreatedAt = item.CreatedAt
                items[i] = updatedItem
                c.JSON(http.StatusOK, updatedItem)
                return
            }}
        }}
        c.JSON(http.StatusNotFound, gin.H{{"error": "Item not found"}})
    }})

    r.DELETE("/api/items/:id", func(c *gin.Context) {{
        id, _ := strconv.Atoi(c.Param("id"))

        mu.Lock()
        defer mu.Unlock()
        for i, item := range items {{
            if item.ID == id {{
                items = append(items[:i], items[i+1:]...)
                c.JSON(http.StatusOK, gin.H{{"message": "Item deleted"}})
                return
            }}
        }}
        c.JSON(http.StatusNotFound, gin.H{{"error": "Item not found"}})
    }})

    r.Run(":8080")
    }}
    ''')
        self._write_file("go.mod", f"module {self.project_name}\n\ngo 1.21\n\nrequire github.com/gin-gonic/gin v1.9.1\n")
