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


class CsharpConsoleMixin:
    def generate_csharp_console(self):
        self._write_file(f"{self.project_name}.csproj", f'''
    <Project Sdk="Microsoft.NET.Sdk">
    <PropertyGroup>
        <OutputType>Exe</OutputType>
        <TargetFramework>net8.0</TargetFramework>
        <ImplicitUsings>enable</ImplicitUsings>
        <Nullable>enable</Nullable>
    </PropertyGroup>
    </Project>
    ''')
        self._write_file("Program.cs", f'''
    using System.Text.Json;

    namespace {self.project_name};

    class Program
    {{
    static List<Item> items = new();
    static int nextId = 1;

    static async Task Main(string[] args)
    {{
        var builder = WebApplication.CreateBuilder(args);
        builder.Services.AddControllers();
        builder.Services.AddCors();

        var app = builder.Build();
        app.UseCors(b => b.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());

        app.MapGet("/", () => Results.Json(new {{ message = "Hello from C#!", project = "{self.project_name}" }}));

        app.MapGet("/health", () => Results.Json(new {{ status = "ok", timestamp = DateTime.UtcNow }}));

        app.MapGet("/api/items", () => Results.Json(items));

        app.MapPost("/api/items", async (HttpContext context) =>
        {{
            var item = await JsonSerializer.DeserializeAsync<Item>(context.Request.Body);
            if (item == null) return Results.BadRequest();

            item.Id = nextId++;
            item.CreatedAt = DateTime.UtcNow;
            items.Add(item);
            return Results.Created($"/api/items/{{item.Id}}", item);
        }});

        app.MapGet("/api/items/{{id}}", (int id) =>
        {{
            var item = items.Find(i => i.Id == id);
            return item != null ? Results.Json(item) : Results.NotFound();
        }});

        app.MapPut("/api/items/{{id}}", async (int id, HttpContext context) =>
        {{
            var item = items.Find(i => i.Id == id);
            if (item == null) return Results.NotFound();

            var update = await JsonSerializer.DeserializeAsync<Item>(context.Request.Body);
            if (update != null)
            {{
                item.Name = update.Name ?? item.Name;
                item.Price = update.Price;
            }}
            return Results.Json(item);
        }});

        app.MapDelete("/api/items/{{id}}", (int id) =>
        {{
            items.RemoveAll(i => i.Id == id);
            return Results.Json(new {{ message = "Item deleted" }});
        }});

        await app.RunAsync();
    }}
    }}

    class Item
    {{
    public int Id {{ get; set; }}
    public string Name {{ get; set; }} = "";
    public double Price {{ get; set; }}
    public DateTime CreatedAt {{ get; set; }}
    }}
    ''')
