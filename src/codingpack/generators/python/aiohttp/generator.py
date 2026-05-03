class PythonAiohttpMixin:
    def generate_python_aiohttp(self):
        self._write_file(
            "app.py",
            self._tp(
                f"""
                from aiohttp import web
                from datetime import datetime

                items = []
                next_id = 1

                async def handle_root(request):
                    return web.json_response(
                        {{"message": "Hello from aiohttp!", "project": "{self.project_name}"}}
                    )

                async def handle_health(request):
                    return web.json_response(
                        {{"status": "ok", "timestamp": datetime.now().isoformat()}}
                    )

                async def handle_get_items(request):
                    return web.json_response(items)

                async def handle_get_item(request):
                    try:
                        item_id = int(request.match_info["id"])
                        item = next((i for i in items if i["id"] == item_id), None)
                        if item is None:
                            return web.json_response({{"error": "Not found"}}, status=404)
                        return web.json_response(item)
                    except ValueError:
                        return web.json_response({{"error": "Invalid id"}}, status=400)

                async def handle_create_item(request):
                    global next_id
                    try:
                        data = await request.json()
                        item = {{
                            "id": next_id,
                            "name": data.get("name"),
                            "price": data.get("price", 0),
                            "created_at": datetime.now().isoformat(),
                        }}
                        items.append(item)
                        next_id += 1
                        return web.json_response(item, status=201)
                    except Exception:
                        return web.json_response({{"error": "Invalid data"}}, status=400)

                async def handle_update_item(request):
                    try:
                        item_id = int(request.match_info["id"])
                        data = await request.json()
                        for item in items:
                            if item["id"] == item_id:
                                item["name"] = data.get("name", item["name"])
                                item["price"] = data.get("price", item["price"])
                                return web.json_response(item)
                        return web.json_response({{"error": "Not found"}}, status=404)
                    except Exception:
                        return web.json_response({{"error": "Invalid data"}}, status=400)

                async def handle_delete_item(request):
                    global items
                    try:
                        item_id = int(request.match_info["id"])
                        items = [x for x in items if x["id"] != item_id]
                        return web.json_response({{"message": "Deleted"}})
                    except ValueError:
                        return web.json_response({{"error": "Invalid id"}}, status=400)

                app = web.Application()
                app.router.add_get("/", handle_root)
                app.router.add_get("/health", handle_health)
                app.router.add_get("/items", handle_get_items)
                app.router.add_get("/items/{{id}}", handle_get_item)
                app.router.add_post("/items", handle_create_item)
                app.router.add_put("/items/{{id}}", handle_update_item)
                app.router.add_delete("/items/{{id}}", handle_delete_item)

                if __name__ == "__main__":
                    web.run_app(app, host="0.0.0.0", port=8080)
                """
            ),
        )
        self._write_file("requirements.txt", "aiohttp==3.9.1\n")
