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


class RubySinatraMixin:
    def generate_ruby_sinatra(self):
        self._write_file("app.rb", f'''
    require 'sinatra'
    require 'json'
    require 'time'

    set :port, 4567
    set :bind, '0.0.0.0'

    $items = []
    $next_id = 1

    before do
    content_type :json
    end

    get '/' do
    {{ message: 'Hello from Sinatra!', project: '{self.project_name}' }}.to_json
    end

    get '/health' do
    {{ status: 'ok', timestamp: Time.now.iso8601 }}.to_json
    end

    get '/api/items' do
    $items.to_json
    end

    post '/api/items' do
    request.body.rewind
    data = JSON.parse(request.body.read)
    item = {{
        id: $next_id,
        name: data['name'],
        price: data['price'] || 0,
        created_at: Time.now.iso8601
    }}
    $items << item
    $next_id += 1
    status 201
    item.to_json
    end

    get '/api/items/:id' do
    item = $items.find {{ |i| i[:id] == params[:id].to_i }}
    if item
        item.to_json
    else
        status 404
        {{ error: 'Item not found' }}.to_json
    end
    end

    put '/api/items/:id' do
    request.body.rewind
    data = JSON.parse(request.body.read)
    item = $items.find {{ |i| i[:id] == params[:id].to_i }}
    if item
        item[:name] = data['name'] if data['name']
        item[:price] = data['price'] if data['price']
        item.to_json
    else
        status 404
        {{ error: 'Item not found' }}.to_json
    end
    end

    delete '/api/items/:id' do
    $items.reject! {{ |i| i[:id] == params[:id].to_i }}
    {{ message: 'Item deleted' }}.to_json
    end
    ''')
        self._write_file("Gemfile", f'''
    source 'https://rubygems.org'
    gem 'sinatra', '~> 3.0'
    gem 'puma', '~> 6.0'
    ''')
