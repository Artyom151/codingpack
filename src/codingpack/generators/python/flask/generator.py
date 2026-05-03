class PythonFlaskMixin:
    def generate_python_flask(self):
        self._write_file(
            "app.py",
            self._tp(
                f"""
                from flask import Flask, abort, jsonify, request
                from flask_cors import CORS
                from datetime import datetime

                app = Flask(__name__)
                CORS(app)

                items = []
                next_id = 1


                @app.route("/")
                def hello():
                    return jsonify(
                        {{"message": "Hello from Flask!", "project": "{self.project_name}"}}
                    )


                @app.route("/health")
                def health():
                    return jsonify(
                        {{
                            "status": "healthy",
                            "timestamp": datetime.now().isoformat(),
                        }}
                    )


                @app.route("/api/items", methods=["GET"])
                def get_items():
                    return jsonify(items)


                @app.route("/api/items/<int:item_id>", methods=["GET"])
                def get_item(item_id):
                    item = next((i for i in items if i["id"] == item_id), None)
                    if item is None:
                        abort(404)
                    return jsonify(item)


                @app.route("/api/items", methods=["POST"])
                def create_item():
                    global next_id
                    if not request.json or "name" not in request.json:
                        abort(400)
                    item = {{
                        "id": next_id,
                        "name": request.json["name"],
                        "price": request.json.get("price", 0),
                        "created_at": datetime.now().isoformat(),
                    }}
                    items.append(item)
                    next_id += 1
                    return jsonify(item), 201


                @app.route("/api/items/<int:item_id>", methods=["PUT"])
                def update_item(item_id):
                    item = next((i for i in items if i["id"] == item_id), None)
                    if item is None:
                        abort(404)
                    item["name"] = request.json.get("name", item["name"])
                    item["price"] = request.json.get("price", item["price"])
                    return jsonify(item)


                @app.route("/api/items/<int:item_id>", methods=["DELETE"])
                def delete_item(item_id):
                    global items
                    items = [i for i in items if i["id"] != item_id]
                    return jsonify({{"result": True}})


                if __name__ == "__main__":
                    app.run(debug=True, host="0.0.0.0", port=5000)
                """
            ),
        )
        self._write_file(
            "requirements.txt",
            self._tp("""\
                Flask==3.0.0
                flask-cors==4.0.0
                python-dotenv==1.0.0
            """),
        )
        self._write_file(".env", "FLASK_APP=app.py\nFLASK_ENV=development\nSECRET_KEY=your-secret-key\n")
