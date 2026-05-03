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


class JavaSpringMixin:
    def generate_java_spring(self):
        self._write_file("pom.xml", f'''<?xml version="1.0" encoding="UTF-8"?>
    <project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>{self.project_name}</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.1.5</version>
    </parent>

    <properties>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
    </project>
    ''')
        self._write_file(f"src/main/java/com/example/{self.project_name}/Application.java", f'''
    package com.example.{self.project_name};

    import org.springframework.boot.SpringApplication;
    import org.springframework.boot.autoconfigure.SpringBootApplication;

    @SpringBootApplication
    public class Application {{
    public static void main(String[] args) {{
        SpringApplication.run(Application.class, args);
    }}
    }}
    ''')
        self._write_file(f"src/main/java/com/example/{self.project_name}/controller/HelloController.java", f'''
    package com.example.{self.project_name}.controller;

    import org.springframework.web.bind.annotation.*;
    import java.util.*;

    @RestController
    @CrossOrigin
    public class HelloController {{

    @GetMapping("/")
    public Map<String, Object> home() {{
        Map<String, Object> response = new HashMap<>();
        response.put("message", "Hello from Spring Boot!");
        response.put("project", "{self.project_name}");
        return response;
    }}

    @GetMapping("/health")
    public Map<String, Object> health() {{
        Map<String, Object> response = new HashMap<>();
        response.put("status", "ok");
        response.put("timestamp", new Date().toString());
        return response;
    }}

    private List<Item> items = new ArrayList<>();
    private int nextId = 1;

    @GetMapping("/api/items")
    public List<Item> getItems() {{
        return items;
    }}

    @PostMapping("/api/items")
    @ResponseStatus(org.springframework.http.HttpStatus.CREATED)
    public Item createItem(@RequestBody Map<String, Object> payload) {{
        Item item = new Item();
        item.setId(nextId++);
        item.setName((String) payload.get("name"));
        Object priceObj = payload.get("price");
        item.setPrice(priceObj instanceof Number ? ((Number) priceObj).doubleValue() : 0.0);
        item.setCreatedAt(new Date());
        items.add(item);
        return item;
    }}

    @GetMapping("/api/items/{{id}}")
    public Item getItem(@PathVariable int id) {{
        return items.stream().filter(i -> i.getId() == id).findFirst()
            .orElseThrow(() -> new RuntimeException("Item not found"));
    }}

    @PutMapping("/api/items/{{id}}")
    public Item updateItem(@PathVariable int id, @RequestBody Map<String, Object> payload) {{
        Item item = items.stream().filter(i -> i.getId() == id).findFirst()
            .orElseThrow(() -> new RuntimeException("Item not found"));
        if (payload.containsKey("name")) {{
            item.setName((String) payload.get("name"));
        }}
        if (payload.containsKey("price")) {{
            Object priceObj = payload.get("price");
            item.setPrice(priceObj instanceof Number ? ((Number) priceObj).doubleValue() : item.getPrice());
        }}
        return item;
    }}

    @DeleteMapping("/api/items/{{id}}")
    public Map<String, String> deleteItem(@PathVariable int id) {{
        items.removeIf(i -> i.getId() == id);
        Map<String, String> response = new HashMap<>();
        response.put("message", "Item deleted");
        return response;
    }}
    }}

    class Item {{
    private int id;
    private String name;
    private double price;
    private Date createdAt;

    public int getId() {{ return id; }}
    public void setId(int id) {{ this.id = id; }}
    public String getName() {{ return name; }}
    public void setName(String name) {{ this.name = name; }}
    public double getPrice() {{ return price; }}
    public void setPrice(double price) {{ this.price = price; }}
    public Date getCreatedAt() {{ return createdAt; }}
    public void setCreatedAt(Date createdAt) {{ this.createdAt = createdAt; }}
    }}
    ''')
        self._write_file("application.properties", "server.port=8080\nspring.application.name=demo\n")
