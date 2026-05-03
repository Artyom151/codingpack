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


class RustActixMixin:
    def generate_rust_actix(self):
        self._write_file("Cargo.toml", f'''
    [package]
    name = "{self.project_name}"
    version = "1.0.0"
    edition = "2021"

    [dependencies]
    actix-web = "4"
    serde = {{ version = "1", features = ["derive"] }}
    serde_json = "1"
    chrono = "0.4"
    env_logger = "0.11"
    ''')
        self._write_file("src/main.rs", f'''
    use actix_web::{{
    web, App, HttpResponse, HttpServer, Responder,
    middleware::Logger,
    }};
    use serde::{{Deserialize, Serialize}};
    use chrono::Utc;
    use std::env;
    use std::sync::Mutex;

    #[derive(Debug, Clone, Serialize, Deserialize)]
    struct Item {{
    id: u32,
    name: String,
    price: f64,
    created_at: String,
    }}

    struct AppState {{
    items: Mutex<Vec<Item>>,
    next_id: Mutex<u32>,
    }}

    async fn root() -> impl Responder {{
    HttpResponse::Ok().json(serde_json::json!({{
        "message": "Hello from Rust/Actix!",
        "project": "{self.project_name}"
    }}))
    }}

    async fn health() -> impl Responder {{
    HttpResponse::Ok().json(serde_json::json!({{
        "status": "ok",
        "timestamp": Utc::now().to_rfc3339()
    }}))
    }}

    async fn get_items(data: web::Data<AppState>) -> impl Responder {{
    let items = data.items.lock().unwrap();
    HttpResponse::Ok().json(&*items)
    }}

    async fn create_item(data: web::Data<AppState>, item: web::Json<serde_json::Value>) -> impl Responder {{
    let mut items = data.items.lock().unwrap();
    let mut next_id = data.next_id.lock().unwrap();

    let new_item = Item {{
        id: *next_id,
        name: item.get("name").and_then(|v| v.as_str()).unwrap_or("").to_string(),
        price: item.get("price").and_then(|v| v.as_f64()).unwrap_or(0.0),
        created_at: Utc::now().to_rfc3339(),
    }};

    items.push(new_item.clone());
    *next_id += 1;

    HttpResponse::Created().json(new_item)
    }}

    async fn get_item(data: web::Data<AppState>, path: web::Path<u32>) -> impl Responder {{
    let id = path.into_inner();
    let items = data.items.lock().unwrap();

    if let Some(item) = items.iter().find(|i| i.id == id) {{
        HttpResponse::Ok().json(item)
    }} else {{
        HttpResponse::NotFound().json(serde_json::json!({{
            "error": "Item not found"
        }}))
    }}
    }}

    async fn update_item(data: web::Data<AppState>, path: web::Path<u32>, updated: web::Json<serde_json::Value>) -> impl Responder {{
    let id = path.into_inner();
    let mut items = data.items.lock().unwrap();

    if let Some(item) = items.iter_mut().find(|i| i.id == id) {{
        if let Some(name) = updated.get("name").and_then(|v| v.as_str()) {{
            item.name = name.to_string();
        }}
        if let Some(price) = updated.get("price").and_then(|v| v.as_f64()) {{
            item.price = price;
        }}
        HttpResponse::Ok().json(item)
    }} else {{
        HttpResponse::NotFound().json(serde_json::json!({{
            "error": "Item not found"
        }}))
    }}
    }}

    async fn delete_item(data: web::Data<AppState>, path: web::Path<u32>) -> impl Responder {{
    let id = path.into_inner();
    let mut items = data.items.lock().unwrap();

    let len_before = items.len();
    items.retain(|i| i.id != id);

    if items.len() < len_before {{
        HttpResponse::Ok().json(serde_json::json!({{
            "message": "Item deleted"
        }}))
    }} else {{
        HttpResponse::NotFound().json(serde_json::json!({{
            "error": "Item not found"
        }}))
    }}
    }}

    #[actix_web::main]
    async fn main() -> std::io::Result<()> {{
    env::set_var("RUST_LOG", "actix_web=info");
    env_logger::init();

    let app_state = web::Data::new(AppState {{
        items: Mutex::new(Vec::new()),
        next_id: Mutex::new(1),
    }});

    println!("Server running on http://localhost:8080");

    HttpServer::new(move || {{
        App::new()
            .wrap(Logger::default())
            .app_data(app_state.clone())
            .route("/", web::get().to(root))
            .route("/health", web::get().to(health))
            .route("/api/items", web::get().to(get_items))
            .route("/api/items", web::post().to(create_item))
            .route("/api/items/{{id}}", web::get().to(get_item))
            .route("/api/items/{{id}}", web::put().to(update_item))
            .route("/api/items/{{id}}", web::delete().to(delete_item))
    }})
    .bind(("0.0.0.0", 8080))?
    .run()
    .await
    }}
    ''')
