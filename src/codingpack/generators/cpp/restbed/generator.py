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


class CppRestbedMixin:
    def generate_cpp_restbed(self):
        self._write_file("main.cpp", f'''
    #include <string>
    #include <vector>
    #include <map>
    #include <mutex>
    #include <chrono>
    #include <iomanip>
    #include <sstream>
    #include <restbed>

    using namespace std;
    using namespace restbed;

    struct Item {{
    int id;
    string name;
    double price;
    string createdAt;
    }};

    vector<Item> items;
    int nextId = 1;
    mutex itemsMutex;

    string getCurrentTimestamp() {{
    auto now = chrono::system_clock::now();
    auto in_time_t = chrono::system_clock::to_time_t(now);
    stringstream ss;
    ss << put_time(gmtime(&in_time_t), "%Y-%m-%dT%H:%M:%SZ");
    return ss.str();
    }}

    void homeHandler(const shared_ptr<Session>& session) {{
    session->close(OK, "{{\\"message\\":\\"Hello from C++/Restbed!\\",\\"project\\":\\"{self.project_name}\\}}",
                   {{"Content-Type", "application/json"}});
    }}

    void healthHandler(const shared_ptr<Session>& session) {{
    session->close(OK, "{{\\"status\\":\\"ok\\",\\"timestamp\\":\\"" + getCurrentTimestamp() + "\\"}}",
                   {{"Content-Type", "application/json"}});
    }}

    void getItemsHandler(const shared_ptr<Session>& session) {{
    lock_guard<mutex> lock(itemsMutex);
    stringstream ss;
    ss << "[";
    for (size_t i = 0; i < items.size(); i++) {{
        if (i > 0) ss << ",";
        ss << "{{\\"id\\":" << items[i].id
           << ",\\"name\\":\\"" << items[i].name << "\\""
           << ",\\"price\\":" << items[i].price
           << ",\\"createdAt\\":\\"" << items[i].createdAt << "\\"}}";
    }}
    ss << "]";
    session->close(OK, ss.str(), {{"Content-Type", "application/json"}});
    }}

    void createItemHandler(const shared_ptr<Session>& session) {{
    auto body = session->get_request_body();
    lock_guard<mutex> lock(itemsMutex);
    Item item;
    item.id = nextId++;
    item.name = "New Item";
    item.price = 0;
    item.createdAt = getCurrentTimestamp();
    items.push_back(item);

    stringstream ss;
    ss << "{{\\"id\\":" << item.id
       << ",\\"name\\":\\"" << item.name << "\\""
       << ",\\"price\\":" << item.price
       << ",\\"createdAt\\":\\"" << item.createdAt << "\\"}}";
    session->close(CREATED, ss.str(), {{"Content-Type", "application/json"}});
    }}

    int main() {{
    auto resource = make_shared<Resource>();
    resource->set_path("/");
    resource->set_method_handler("GET", homeHandler);

    auto healthResource = make_shared<Resource>();
    healthResource->set_path("/health");
    healthResource->set_method_handler("GET", healthHandler);

    auto itemsResource = make_shared<Resource>();
    itemsResource->set_path("/api/items");
    itemsResource->set_method_handler("GET", getItemsHandler);
    itemsResource->set_method_handler("POST", createItemHandler);

    auto settings = make_shared<Settings>();
    settings->set_port(8080);
    settings->set_default_header("Connection", "close");

    Service service;
    service.publish(resource);
    service.publish(healthResource);
    service.publish(itemsResource);
    service.start(settings);

    return 0;
    }}
    ''')
        self._write_file("CMakeLists.txt", f'''
    cmake_minimum_required(VERSION 3.10)
    project({self.project_name})

    set(CMAKE_CXX_STANDARD 17)

    find_package(PkgConfig REQUIRED)
    pkg_check_modules(RESTBED required restbed)

    add_executable(${{PROJECT_NAME}} main.cpp)
    target_include_directories(${{PROJECT_NAME}} PRIVATE ${{RESTBED_INCLUDE_DIRS}})
    target_link_libraries(${{PROJECT_NAME}} ${{RESTBED_LIBRARIES}})
    ''')
