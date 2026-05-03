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


class PhpSymfonyMixin:
    def generate_php_symfony(self):
        self._write_file("composer.json", json.dumps({
            "require": {
                "php": ">=8.1",
                "symfony/framework-bundle": "^6.3",
                "symfony/routing": "^6.3"
            }
        }, indent=2))
        self._write_file("public/index.php", r'''
    <?php

    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\JsonResponse;
    use Symfony\Component\Routing\Matcher\UrlMatcher;
    use Symfony\Component\Routing\RequestContext;
    use Symfony\Component\Routing\Route;
    use Symfony\Component\Routing\RouteCollection;

    require_once __DIR__.'/../vendor/autoload.php';

    $items = [];
    $nextId = 1;

    $routes = new RouteCollection();
    $routes->add('home', new Route('/', ['_controller' => function() {
    return new JsonResponse(['message' => 'Hello from Symfony!', 'project' => 'SymfonyApp']);
    }]));
    $routes->add('health', new Route('/health', ['_controller' => function() {
    return new JsonResponse(['status' => 'ok', 'timestamp' => date(DATE_ISO8601)]);
    }]));
    $routes->add('get_items', new Route('/api/items', ['_controller' => function() use (&$items) {
    return new JsonResponse(array_values($items));
    }]));
    $routes->add('create_item', new Route('/api/items', ['_controller' => function(Request $request) use (&$items, &$nextId) {
    $data = json_decode($request->getContent(), true);
    $item = [
        'id' => $nextId++,
        'name' => $data['name'],
        'price' => $data['price'] ?? 0,
        'created_at' => date(DATE_ISO8601)
    ];
    $items[$item['id']] = $item;
    return new JsonResponse($item, 201);
    }], methods: ['POST']));
    $routes->add('get_item', new Route('/api/items/{id}', ['_controller' => function($id) use (&$items) {
    if (!isset($items[$id])) {
        return new JsonResponse(['error' => 'Item not found'], 404);
    }
    return new JsonResponse($items[$id]);
    }]));
    $routes->add('update_item', new Route('/api/items/{id}', ['_controller' => function(Request $request, $id) use (&$items) {
    if (!isset($items[$id])) {
        return new JsonResponse(['error' => 'Item not found'], 404);
    }
    $data = json_decode($request->getContent(), true);
    if (isset($data['name'])) $items[$id]['name'] = $data['name'];
    if (isset($data['price'])) $items[$id]['price'] = $data['price'];
    return new JsonResponse($items[$id]);
    }], methods: ['PUT']));
    $routes->add('delete_item', new Route('/api/items/{id}', ['_controller' => function($id) use (&$items) {
    unset($items[$id]);
    return new JsonResponse(['message' => 'Item deleted']);
    }], methods: ['DELETE']));

    $context = new RequestContext();
    $context->fromRequest(Request::createFromGlobals());
    $matcher = new UrlMatcher($routes, $context);

    try {
    $parameters = $matcher->match($_SERVER['REQUEST_URI']);
    $response = $parameters['_controller']();
    } catch (Exception $e) {
    $response = new JsonResponse(['error' => 'Not found'], 404);
    }

    $response->send();
    ''')
