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


class KotlinSpringMixin:
    def generate_kotlin_spring(self):
        self._write_file("pom.xml", f'''<?xml version="1.0" encoding="UTF-8"?>
    <project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>{self.project_name}</artifactId>
    <version>1.0.0</version>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.1.5</version>
    </parent>

    <properties>
        <kotlin.version>1.9.20</kotlin.version>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.jetbrains.kotlin</groupId>
            <artifactId>kotlin-stdlib-jdk8</artifactId>
        </dependency>
        <dependency>
            <groupId>org.jetbrains.kotlin</groupId>
            <artifactId>kotlin-reflect</artifactId>
        </dependency>
    </dependencies>

    <build>
        <sourceDirectory>${{project.basedir}}/src/main/kotlin</sourceDirectory>
        <plugins>
            <plugin>
                <groupId>org.jetbrains.kotlin</groupId>
                <artifactId>kotlin-maven-plugin</artifactId>
                <version>${{kotlin.version}}</version>
                <executions>
                    <execution>
                        <id>compile</id>
                        <phase>compile</phase>
                        <goals>
                            <goal>compile</goal>
                        </goals>
                    </execution>
                </executions>
            </plugin>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
    </project>
    ''')
        self._write_file(f"src/main/kotlin/com/example/{self.project_name}/Application.kt", f'''
    package com.example.{self.project_name}

    import org.springframework.boot.autoconfigure.SpringBootApplication
    import org.springframework.boot.runApplication

    @SpringBootApplication
    class Application

    fun main(args: Array<String>) {{
    runApplication<Application>(*args)
    }}
    ''')
        self._write_file(f"src/main/kotlin/com/example/{self.project_name}/controller/HelloController.kt", f'''
    package com.example.{self.project_name}.controller

    import org.springframework.web.bind.annotation.*
    import java.util.*
    import java.util.concurrent.CopyOnWriteArrayList
    import java.util.concurrent.atomic.AtomicInteger

    @RestController
    @CrossOrigin
    class HelloController {{

    @GetMapping("/")
    fun home(): Map<String, Any> = mapOf(
        "message" to "Hello from Kotlin/Spring Boot!",
        "project" to "{self.project_name}"
    )

    @GetMapping("/health")
    fun health(): Map<String, Any> = mapOf(
        "status" to "ok",
        "timestamp" to Date().toString()
    )

    data class Item(
        var id: Int = 0,
        var name: String = "",
        var price: Double = 0.0,
        var createdAt: Date = Date()
    )

    private val items = CopyOnWriteArrayList<Item>()
    private val counter = AtomicInteger(1)

    @GetMapping("/api/items")
    fun getItems(): List<Item> = items

    @PostMapping("/api/items")
    @ResponseStatus(org.springframework.http.HttpStatus.CREATED)
    fun createItem(@RequestBody payload: Map<String, Any>): Item {{
        val item = Item(
            id = counter.getAndIncrement(),
            name = payload["name"] as? String ?: "",
            price = (payload["price"] as? Number)?.toDouble() ?: 0.0,
            createdAt = Date()
        )
        items.add(item)
        return item
    }}

    @GetMapping("/api/items/{{id}}")
    fun getItem(@PathVariable id: Int): Item =
        items.find {{ it.id == id }} ?: throw RuntimeException("Item not found")

    @PutMapping("/api/items/{{id}}")
    fun updateItem(@PathVariable id: Int, @RequestBody payload: Map<String, Any>): Item {{
        val item = items.find {{ it.id == id }} ?: throw RuntimeException("Item not found")
        payload["name"]?.let {{ item.name = it as String }}
        (payload["price"] as? Number)?.toDouble()?.let {{ item.price = it }}
        return item
    }}

    @DeleteMapping("/api/items/{{id}}")
    fun deleteItem(@PathVariable id: Int): Map<String, String> {{
        items.removeIf {{ it.id == id }}
        return mapOf("message" to "Item deleted")
    }}
    }}
    ''')
