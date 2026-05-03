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


class ZigHttpMixin:
    def generate_zig_http(self):
        self._write_file("build.zig", f'''
    const std = @import("std");

    pub fn build(b: *std.Build) void {{
    const target = b.standardTargetOptions(.{{}});
    const optimize = b.standardOptimizeOption(.{{}});

    const exe = b.addExecutable(.{{
        .name = "{self.project_name}",
        .root_source_file = .{{ .path = "src/main.zig" }},
        .target = target,
        .optimize = optimize,
    }});

    b.installArtifact(exe);

    const run_cmd = b.addRunArtifact(exe);
    run_cmd.step.dependOn(b.getInstallStep());

    const run_step = b.step("run", "Run the app");
    run_step.dependOn(&run_cmd.step);
    }}
    ''')
        self._write_file("src/main.zig", f'''
    const std = @import("std");
    const net = std.net;
    const mem = std.mem;
    const fmt = std.fmt;

    const Items = std.ArrayList(Item);
    var items = Items.init(std.heap.page_allocator);
    var next_id: u32 = 1;

    const Item = struct {{
    id: u32,
    name: []const u8,
    price: f64,
    created_at: []const u8,
    }};

    fn handle_request(stream: net.Stream) !void {{
    var buffer: [4096]u8 = undefined;
    const bytes_read = try stream.read(&buffer);
    const request = buffer[0..bytes_read];

    const response = blk: {{
        if (mem.indexOf(u8, request, "GET / ")) |_| {{
            break :blk try fmt.allocPrint(
                std.heap.page_allocator,
                "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{{}}\\r\n",
                .{{"{{ \\"message\\": \\"Hello from Zig!\\", \\"project\\": \\"{self.project_name}\\" }}"}}
            );
        }}
        break :blk try fmt.allocPrint(
            std.heap.page_allocator,
            "HTTP/1.1 404 Not Found\r\nContent-Type: application/json\r\n\r\n{{}}\\r\n",
            .{{"{{ \\"error\\": \\"Not found\\" }}"}}
        );
    }};

    _ = try stream.write(response);
    stream.close();
    }}

    pub fn main() !void {{
    const addr = try net.Address.parseIp("127.0.0.1", 8080);
    var server = try net.StreamServer.init();
    defer server.deinit();

    try server.listen(addr);
    std.debug.print("Server running on http://127.0.0.1:8080\\n", .{{}});

    while (true) {{
        const conn = try server.accept();
        _ = try std.Thread.spawn(.{{}}, handle_request, .{{conn}});
    }}
    }}
    ''')
