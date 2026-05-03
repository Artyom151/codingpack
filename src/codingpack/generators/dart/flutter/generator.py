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


class DartFlutterMixin:
    def generate_dart_flutter(self):
        self._write_file("pubspec.yaml", f'''
    name: {self.project_name}
    description: A new Flutter project.
    version: 1.0.0

    environment:
    sdk: '>=3.0.0 <4.0.0'

    dependencies:
    flutter:
        sdk: flutter
    http: ^1.1.0

    flutter:
    uses-material-design: true
    ''')
        self._write_file("lib/main.dart", f'''
    import 'package:flutter/material.dart';
    import 'package:http/http.dart' as http;
    import 'dart:convert';

    void main() {{
    runApp(MyApp());
    }}

    class MyApp extends StatelessWidget {{
    @override
    Widget build(BuildContext context) {{
        return MaterialApp(
            title: '{self.project_name}',
            theme: ThemeData(
                primarySwatch: Colors.blue,
            ),
            home: MyHomePage(),
        );
    }}
    }}

    class MyHomePage extends StatefulWidget {{
    @override
    _MyHomePageState createState() => _MyHomePageState();
    }}

    class _MyHomePageState extends State<MyHomePage> {{
    String _message = 'Loading...';
    List<Map<String, dynamic>> _items = [];
    final TextEditingController _controller = TextEditingController();

    @override
    void initState() {{
        super.initState();
        _fetchMessage();
    }}

    Future<void> _fetchMessage() async {{
        try {{
            final response = await http.get(Uri.parse('http://localhost:5000/'));
            if (response.statusCode == 200) {{
                setState(() {{
                    _message = jsonDecode(response.body)['message'];
                }});
            }}
        }} catch (e) {{
            setState(() {{
                _message = 'Error connecting to server';
            }});
        }}
    }}

    void _addItem() {{
        if (_controller.text.isNotEmpty) {{
            setState(() {{
                _items.add({{
                    'id': DateTime.now().millisecondsSinceEpoch,
                    'name': _controller.text,
                }});
                _controller.clear();
            }});
        }}
    }}

    void _removeItem(int id) {{
        setState(() {{
            _items.removeWhere((item) => item['id'] == id);
        }});
    }}

    @override
    Widget build(BuildContext context) {{
        return Scaffold(
            appBar: AppBar(
                title: Text('Flutter App'),
            ),
            body: Padding(
                padding: const EdgeInsets.all(20.0),
                child: Column(
                    children: [
                        Text(_message, style: TextStyle(fontSize: 18)),
                        SizedBox(height: 20),
                        Row(
                            children: [
                                Expanded(
                                    child: TextField(
                                        controller: _controller,
                                        decoration: InputDecoration(
                                            hintText: 'Enter item name',
                                            border: OutlineInputBorder(),
                                        ),
                                    ),
                                ),
                                SizedBox(width: 10),
                                ElevatedButton(
                                    onPressed: _addItem,
                                    child: Text('Add'),
                                ),
                            ],
                        ),
                        SizedBox(height: 20),
                        Expanded(
                            child: ListView.builder(
                                itemCount: _items.length,
                                itemBuilder: (context, index) {{
                                    return Card(
                                        child: ListTile(
                                            title: Text(_items[index]['name']),
                                            trailing: IconButton(
                                                icon: Icon(Icons.delete),
                                                onPressed: () => _removeItem(_items[index]['id']),
                                            ),
                                        ),
                                    );
                                }},
                            ),
                        ),
                    ],
                ),
            ),
        );
    }}
    }}
    ''')
