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


class ScalaPlayMixin:
    def generate_scala_play(self):
        self._write_file("project/build.properties", "sbt.version=1.9.9\n")
        self._write_file("project/plugins.sbt", """
addSbtPlugin("com.typesafe.play" % "sbt-plugin" % "2.9.5")
""")
        self._write_file("build.sbt", f'''
    name := "{self.project_name}"
    version := "1.0"
    scalaVersion := "2.13.12"

    lazy val root = (project in file("."))
      .enablePlugins(PlayScala)

    libraryDependencies ++= Seq(
      guice,
      "com.fasterxml.jackson.module" %% "jackson-module-scala" % "2.15.3"
    )
    ''')
        self._write_file("conf/routes", f'''
    GET     /                       controllers.HomeController.index
    GET     /health                 controllers.HomeController.health
    GET     /api/items              controllers.HomeController.getItems
    POST    /api/items              controllers.HomeController.createItem
    GET     /api/items/:id          controllers.HomeController.getItem(id: Int)
    PUT     /api/items/:id          controllers.HomeController.updateItem(id: Int)
    DELETE  /api/items/:id          controllers.HomeController.deleteItem(id: Int)
    ''')
        self._write_file("app/controllers/HomeController.scala", f'''
    package controllers

    import javax.inject._
    import play.api.mvc._
    import play.api.libs.json._
    import scala.collection.mutable
    import java.util.Date

    @Singleton
    class HomeController @Inject()(cc: ControllerComponents) extends AbstractController(cc) {{

    case class Item(id: Int, name: String, price: Double, createdAt: Date)
    implicit val itemFormat = Json.format[Item]

    private val items = mutable.ListBuffer[Item]()
    private var nextId = 1

    def index = Action {{
        Ok(Json.obj("message" -> "Hello from Scala/Play!", "project" -> "{self.project_name}"))
    }}

    def health = Action {{
        Ok(Json.obj("status" -> "ok", "timestamp" -> new Date().toString))
    }}

    def getItems = Action {{
        Ok(Json.toJson(items.toList))
    }}

    def createItem = Action(parse.json) {{ request =>
        val name = (request.body \\ "name").asOpt[String].getOrElse("")
        val price = (request.body \\ "price").asOpt[Double].getOrElse(0.0)
        val item = Item(nextId, name, price, new Date())
        items += item
        nextId += 1
        Created(Json.toJson(item))
    }}

    def getItem(id: Int) = Action {{
        items.find(_.id == id) match {{
            case Some(item) => Ok(Json.toJson(item))
            case None => NotFound(Json.obj("error" -> "Item not found"))
        }}
    }}

    def updateItem(id: Int) = Action(parse.json) {{ request =>
        items.find(_.id == id) match {{
            case Some(item) =>
                val name = (request.body \\ "name").asOpt[String].getOrElse(item.name)
                val price = (request.body \\ "price").asOpt[Double].getOrElse(item.price)
                val updated = item.copy(name = name, price = price)
                items -= item
                items += updated
                Ok(Json.toJson(updated))
            case None => NotFound(Json.obj("error" -> "Item not found"))
        }}
    }}

    def deleteItem(id: Int) = Action {{
        items --= items.filter(_.id == id)
        Ok(Json.obj("message" -> "Item deleted"))
    }}

    }}
    ''')
        self._write_file("conf/application.conf", '''
    play.application.loader = "play.ApplicationLoader"
    play.crypto.secret = "secret"
    play.filters.hosts.allowed = ["*"]
    ''')
