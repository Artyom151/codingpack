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


class CsharpAspnetMixin:
    def generate_csharp_aspnet(self):
        self._write_file(f"{self.project_name}.csproj", f'''
    <Project Sdk="Microsoft.NET.Sdk.Web">
    <PropertyGroup>
        <TargetFramework>net8.0</TargetFramework>
        <Nullable>enable</Nullable>
        <ImplicitUsings>enable</ImplicitUsings>
    </PropertyGroup>
    </Project>
    ''')
        self._write_file("Program.cs", '''
    using Microsoft.AspNetCore.Builder;
    using Microsoft.AspNetCore.Hosting;
    using Microsoft.Extensions.DependencyInjection;
    using Microsoft.Extensions.Hosting;
    using System.Collections.Concurrent;

    var builder = WebApplication.CreateBuilder(args);
    builder.Services.AddControllers();
    builder.Services.AddCors();

    var app = builder.Build();

    app.UseCors(builder => builder.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());
    app.MapControllers();
    app.Run();
    ''')
        self._write_file("Controllers/HelloController.cs", f'''
    using Microsoft.AspNetCore.Mvc;
    using System.Collections.Concurrent;
    using System.Threading;

    namespace {self.project_name}.Controllers;

    [ApiController]
    [Route("/")]
    public class HelloController : ControllerBase
    {{
    [HttpGet]
    public IActionResult Home()
    {{
        return Ok(new {{ message = "Hello from ASP.NET Core!", project = "{self.project_name}" }});
    }}

    [HttpGet("health")]
    public IActionResult Health()
    {{
        return Ok(new {{ status = "ok", timestamp = DateTime.UtcNow.ToString("o") }});
    }}

    public class Item
    {{
        public int Id {{ get; set; }}
        public string Name {{ get; set; }} = "";
        public double Price {{ get; set; }}
        public DateTime CreatedAt {{ get; set; }}
    }}

    private static readonly ConcurrentDictionary<int, Item> _items = new();
    private static int _nextId = 1;

    [HttpGet("api/items")]
    public IActionResult GetItems()
    {{
        return Ok(_items.Values);
    }}

    [HttpPost("api/items")]
    public IActionResult CreateItem([FromBody] dynamic payload)
    {{
        var id = Interlocked.Increment(ref _nextId);
        var item = new Item
        {{
            Id = id,
            Name = payload.GetProperty("name").GetString(),
            Price = payload.GetProperty("price").GetDouble(),
            CreatedAt = DateTime.UtcNow
        }};
        _items[id] = item;
        return CreatedAtAction(nameof(GetItem), new {{ id }}, item);
    }}

    [HttpGet("api/items/{{id}}")]
    public IActionResult GetItem(int id)
    {{
        if (_items.TryGetValue(id, out var item))
            return Ok(item);
        return NotFound();
    }}

    [HttpPut("api/items/{{id}}")]
    public IActionResult UpdateItem(int id, [FromBody] dynamic payload)
    {{
        if (!_items.TryGetValue(id, out var item))
            return NotFound();

        if (payload.TryGetProperty("name", out var name))
            item.Name = name.GetString();
        if (payload.TryGetProperty("price", out var price))
            item.Price = price.GetDouble();

        _items[id] = item;
        return Ok(item);
    }}

    [HttpDelete("api/items/{{id}}")]
    public IActionResult DeleteItem(int id)
    {{
        _items.TryRemove(id, out _);
        return Ok(new {{ message = "Item deleted" }});
    }}
    }}
    ''')
        self._write_file("appsettings.json", '''
    {
    "Logging": {
        "LogLevel": {
            "Default": "Information",
            "Microsoft.AspNetCore": "Warning"
        }
    },
    "AllowedHosts": "*"
    }
    ''')
