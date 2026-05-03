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


class RustAxumMixin:
    def generate_rust_axum(self):
        self._write_file("Cargo.toml", f'''
    [package]
    name = "{self.project_name}"
    version = "1.0.0"
    edition = "2021"

    [dependencies]
    tokio = {{ version = "1", features = ["full"] }}
    axum = "0.7"
    serde = {{ version = "1", features = ["derive"] }}
    serde_json = "1"
    chrono = "0.4"
    tower-http = {{ version = "0.5", features = ["cors"] }}
    ''')
        self._write_file("src/main.rs", f'''
    use axum::{{
    extract::State,
    Json, Router, response::Json as JsonResponse,
    routing::get,
    http::StatusCode,
    }};
    use serde::{{Deserialize, Serialize}};
    use chrono::Utc;
    use std::sync::Arc;
    use tokio::sync::Mutex;
    use tower_http::cors::CorsLayer;

    #[derive(Debug, Clone, Serialize, Deserialize)]
    struct Item {{
    id: u32,
    name: String,
    price: f64,
    created_at: String,
    }}

    #[derive(Debug, Default)]
    struct AppState {{
    items: Vec<Item>,
    next_id: u32,
    }}

    async fn root() -> JsonResponse<serde_json::Value> {{
    Json(serde_json::json!({{
        "message": "Hello from Rust/Axum!",
        "project": "{self.project_name}"
    }}))
    }}

    async fn health() -> JsonResponse<serde_json::Value> {{
    Json(serde_json::json!({{
        "status": "ok",
        "timestamp": Utc::now().to_rfc3339()
    }}))
    }}

    async fn get_items(State(state): State<Arc<Mutex<AppState>>>) -> JsonResponse<Vec<Item>> {{
    let st = state.lock().await;
    Json(st.items.clone())
    }}

    async fn create_item(
    State(state): State<Arc<Mutex<AppState>>>,
    Json(payload): Json<serde_json::Value>,
    ) -> (StatusCode, JsonResponse<Item>) {{
    let mut st = state.lock().await;
    let id = st.next_id;
    st.next_id += 1;

    let item = Item {{
        id,
        name: payload.get("name").and_then(|v| v.as_str()).unwrap_or("").to_string(),
        price: payload.get("price").and_then(|v| v.as_f64()).unwrap_or(0.0),
        created_at: Utc::now().to_rfc3339(),
    }};

    st.items.push(item.clone());
    (StatusCode::CREATED, Json(item))
    }}

    async fn get_item(
    State(state): State<Arc<Mutex<AppState>>>,
    axum::extract::Path(id): axum::extract::Path<u32>,
    ) -> Result<JsonResponse<Item>, StatusCode> {{
    let st = state.lock().await;
    if let Some(item) = st.items.iter().find(|i| i.id == id) {{
        Ok(Json(item.clone()))
    }} else {{
        Err(StatusCode::NOT_FOUND)
    }}
    }}

    async fn update_item(
    State(state): State<Arc<Mutex<AppState>>>,
    axum::extract::Path(id): axum::extract::Path<u32>,
    Json(payload): Json<serde_json::Value>,
    ) -> Result<JsonResponse<Item>, StatusCode> {{
    let mut st = state.lock().await;
    if let Some(item) = st.items.iter_mut().find(|i| i.id == id) {{
        if let Some(name) = payload.get("name").and_then(|v| v.as_str()) {{
            item.name = name.to_string();
        }}
        if let Some(price) = payload.get("price").and_then(|v| v.as_f64()) {{
            item.price = price;
        }}
        Ok(Json(item.clone()))
    }} else {{
        Err(StatusCode::NOT_FOUND)
    }}
    }}

    async fn delete_item(
    State(state): State<Arc<Mutex<AppState>>>,
    axum::extract::Path(id): axum::extract::Path<u32>,
    ) -> Result<JsonResponse<serde_json::Value>, StatusCode> {{
    let mut st = state.lock().await;
    let initial_len = st.items.len();
    st.items.retain(|i| i.id != id);
    if st.items.len() < initial_len {{
        Ok(Json(serde_json::json!({{
            "message": "Item deleted"
        }})))
    }} else {{
        Err(StatusCode::NOT_FOUND)
    }}
    }}

    #[tokio::main]
    async fn main() {{
    let state = Arc::new(Mutex::new(AppState::default()));

    let app = Router::new()
        .route("/", get(root))
        .route("/health", get(health))
        .route("/api/items", get(get_items).post(create_item))
        .route("/api/items/:id", get(get_item).put(update_item).delete(delete_item))
        .layer(CorsLayer::permissive())
        .with_state(state);

    let listener = tokio::net::TcpListener::bind("0.0.0.0:8080").await.unwrap();
    println!("Server running on http://localhost:8080");
    axum::serve(listener, app).await.unwrap();
    }}
    ''')
        self._write_file(".gitignore", "/target\nCargo.lock\n")
