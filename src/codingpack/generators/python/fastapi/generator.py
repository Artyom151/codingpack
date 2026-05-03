class PythonFastapiMixin:
    def generate_python_fastapi(self):
        self._write_file(
            "main.py",
            self._tp(
                f"""
                from datetime import datetime
                from typing import List, Optional

                import uvicorn
                from fastapi import FastAPI, HTTPException
                from fastapi.middleware.cors import CORSMiddleware
                from pydantic import BaseModel

                app = FastAPI(title="{self.project_name}", version="1.0.0")

                app.add_middleware(
                    CORSMiddleware,
                    allow_origins=["*"],
                    allow_credentials=True,
                    allow_methods=["*"],
                    allow_headers=["*"],
                )

                class Item(BaseModel):
                    id: Optional[int] = None
                    name: str
                    price: float
                    description: Optional[str] = None
                    created_at: Optional[datetime] = None

                items_db: List[Item] = []
                current_id = 1

                @app.get("/")
                async def root():
                    return {{
                        "message": "Hello from FastAPI!",
                        "project": "{self.project_name}",
                    }}

                @app.get("/health")
                async def health():
                    return {{"status": "ok", "timestamp": datetime.now().isoformat()}}

                @app.get("/items", response_model=List[Item])
                async def get_items():
                    return items_db

                @app.get("/items/{{item_id}}", response_model=Item)
                async def get_item(item_id: int):
                    for item in items_db:
                        if item.id == item_id:
                            return item
                    raise HTTPException(status_code=404, detail="Item not found")

                @app.post("/items", response_model=Item, status_code=201)
                async def create_item(item: Item):
                    global current_id
                    item.id = current_id
                    item.created_at = datetime.now()
                    items_db.append(item)
                    current_id += 1
                    return item

                @app.put("/items/{{item_id}}", response_model=Item)
                async def update_item(item_id: int, item: Item):
                    for idx, existing in enumerate(items_db):
                        if existing.id == item_id:
                            item.id = item_id
                            item.created_at = existing.created_at
                            items_db[idx] = item
                            return item
                    raise HTTPException(status_code=404, detail="Item not found")

                @app.delete("/items/{{item_id}}")
                async def delete_item(item_id: int):
                    global items_db
                    items_db = [x for x in items_db if x.id != item_id]
                    return {{"message": "Item deleted successfully"}}

                if __name__ == "__main__":
                    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
                """
            ),
        )
        self._write_file(
            "requirements.txt",
            self._tp("""\
                fastapi==0.108.0
                uvicorn[standard]==0.25.0
                pydantic==2.5.0
                python-dotenv==1.0.0
            """),
        )
        self._write_file(".env", "ENVIRONMENT=development\nDEBUG=True\n")
