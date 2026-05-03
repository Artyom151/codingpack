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


class RubyRailsMixin:
    def generate_ruby_rails(self):
        self._write_file("Gemfile", f'''
    source 'https://rubygems.org'

    gem 'rails', '~> 7.1'
    gem 'sqlite3', '~> 1.4'
    gem 'puma', '~> 6.0'
    ''')
        self._write_file("config/routes.rb", f'''
    Rails.application.routes.draw do
    get '/', to: 'application#home'
    get '/health', to: 'application#health'
    get '/api/items', to: 'application#get_items'
    post '/api/items', to: 'application#create_item'
    get '/api/items/:id', to: 'application#get_item'
    put '/api/items/:id', to: 'application#update_item'
    delete '/api/items/:id', to: 'application#delete_item'
    end
    ''')
        self._write_file("app/controllers/application_controller.rb", f'''
    class ApplicationController < ActionController::API
    $items = []
    $next_id = 1

    def home
        render json: {{ message: 'Hello from Ruby on Rails!', project: '{self.project_name}' }}
    end

    def health
        render json: {{ status: 'ok', timestamp: Time.now.iso8601 }}
    end

    def get_items
        render json: $items
    end

    def create_item
        item = {{
            id: $next_id,
            name: params[:name],
            price: params[:price] || 0,
            created_at: Time.now.iso8601
        }}
        $items << item
        $next_id += 1
        render json: item, status: :created
    end

    def get_item
        item = $items.find {{ |i| i[:id] == params[:id].to_i }}
        if item
            render json: item
        else
            render json: {{ error: 'Item not found' }}, status: :not_found
        end
    end

    def update_item
        item = $items.find {{ |i| i[:id] == params[:id].to_i }}
        if item
            item[:name] = params[:name] if params[:name]
            item[:price] = params[:price] if params[:price]
            render json: item
        else
            render json: {{ error: 'Item not found' }}, status: :not_found
        end
    end

    def delete_item
        $items.reject! {{ |i| i[:id] == params[:id].to_i }}
        render json: {{ message: 'Item deleted' }}
    end
    end
    ''')
        self._write_file("config.ru", '''
    require_relative "config/environment"
    run Rails.application
    Rails.application.load_server
    ''')
