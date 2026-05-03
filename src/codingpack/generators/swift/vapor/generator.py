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


class SwiftVaporMixin:
    def generate_swift_vapor(self):
        self._write_file("Package.swift", f'''
    // swift-tools-version:5.9
    import PackageDescription

    let package = Package(
    name: "{self.project_name}",
    platforms: [
        .macOS(.v13)
    ],
    dependencies: [
        .package(url: "https://github.com/vapor/vapor.git", from: "4.89.0"),
    ],
    targets: [
        .executableTarget(
            name: "{self.project_name}",
            dependencies: [
                .product(name: "Vapor", package: "vapor")
            ]
        )
    ]
    )
    ''')
        self._write_file("Sources/main.swift", f'''
    import Vapor

    struct Item: Content {{
    let id: UUID
    var name: String
    var price: Double
    let createdAt: Date
    }}

    var items: [UUID: Item] = [:]

    func routes(_ app: Application) throws {{
    app.get {{ req in
        return ["message": "Hello from Vapor!", "project": "{self.project_name}"]
    }}

    app.get("health") {{ req in
        return ["status": "ok", "timestamp": ISO8601DateFormatter().string(from: Date())]
    }}

    app.get("api", "items") {{ req -> [Item] in
        return Array(items.values)
    }}

    app.post("api", "items") {{ req -> Item in
        let item = try req.content.decode(Item.self)
        let newItem = Item(id: UUID(), name: item.name, price: item.price, createdAt: Date())
        items[newItem.id] = newItem
        return newItem
    }}

    app.get("api", "items", ":id") {{ req -> Item in
        guard let id = req.parameters.get("id", as: UUID.self),
              let item = items[id] else {{
            throw Abort(.notFound)
        }}
        return item
    }}

    app.put("api", "items", ":id") {{ req -> Item in
        guard let id = req.parameters.get("id", as: UUID.self),
              var item = items[id] else {{
            throw Abort(.notFound)
        }}
        let updated = try req.content.decode(Item.self)
        item.name = updated.name
        item.price = updated.price
        items[id] = item
        return item
    }}

    app.delete("api", "items", ":id") {{ req -> HTTPStatus in
        guard let id = req.parameters.get("id", as: UUID.self),
              items[id] != nil else {{
            throw Abort(.notFound)
        }}
        items[id] = nil
        return .ok
    }}
    }}

    @main
    struct Main {{
    static func main() throws {{
        var env = try Environment.detect()
        try LoggingSystem.bootstrap(from: &env)
        let app = Application(env)
        defer {{ app.shutdown() }}
        try routes(app)
        try app.run()
    }}
    }}
    ''')
