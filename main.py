import os
import shutil
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.staticfiles import StaticFiles
from uuid import uuid4
from sqlalchemy.orm import Session
from starlette.responses import FileResponse

import crud
import models
import schemas
import database
from fastapi import Query

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="Game Items Wiki API",
    description="Википедия игровых предметов",
    version="1.0.0"
)

os.makedirs("static/images", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/")
def read_root():
    return FileResponse("index.html")



def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Добро пожаловать в википедию игровых предметов!"}

@app.get("/items/", response_model=list[schemas.ItemResponse])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = crud.get_items(db, skip=skip, limit=limit)
    return items

@app.get("/items/{item_id}", response_model=schemas.ItemResponse)
def read_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Предмет не найден")
    return item

@app.post("/items/", response_model=schemas.ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    return crud.create_item(db, item)

@app.put("/items/{item_id}", response_model=schemas.ItemResponse)
def update_item(item_id: int, item_update: schemas.ItemUpdate, db: Session = Depends(get_db)):
    item = crud.update_item(db, item_id, item_update)
    if item is None:
        raise HTTPException(status_code=404, detail="Предмет не найден")
    return item

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.delete_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Предмет не найден")
    return None

@app.post("/items/{item_id}/upload-image/", response_model=schemas.ItemResponse)
async def upload_item_image(
    item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Предмет не найден")


    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Файл должен быть изображением")


    file_extension = file.filename.split(".")[-1]
    filename = f"{uuid4()}.{file_extension}"
    file_path = f"static/images/{filename}"


    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)


    item.image_url = f"/static/images/{filename}"
    db.commit()
    db.refresh(item)

    return item


@app.delete("/items/{item_id}/image/", status_code=status.HTTP_204_NO_CONTENT)
def delete_item_image(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item or not item.image_url:
        raise HTTPException(status_code=404, detail="Изображение не найдено")

    file_path = item.image_url[1:]
    if os.path.exists(file_path):
        os.remove(file_path)

    item.image_url = None
    db.commit()

    return None

@app.get("/search/", response_model=list[schemas.ItemResponse])
def search_items(
    q: str | None = Query(None, description="Поиск по названию предмета"),
    skip: int = Query(0, ge=0, description="Пропустить записи"),
    limit: int = Query(50, ge=1, le=200, description="Максимум предметов в ответе"),
    db: Session = Depends(get_db)
):
    items = crud.search_items_by_name(db=db, query=q, skip=skip, limit=limit)
    return items

@app.post("/categories/", response_model=schemas.CategoryResponse, status_code=201)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    return crud.create_category(db=db, category=category)

@app.get("/categories/", response_model=list[schemas.CategoryResponse])
def read_categories(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_categories(db=db, skip=skip, limit=limit)

@app.get("/categories/{category_id}", response_model=schemas.CategoryResponse)
def read_category(category_id: int, db: Session = Depends(get_db)):
    category = crud.get_category(db=db, category_id=category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return category

@app.put("/categories/{category_id}", response_model=schemas.CategoryResponse)
def update_category_endpoint(category_id: int, category: schemas.CategoryUpdate, db: Session = Depends(get_db)):
    updated = crud.update_category(db=db, category_id=category_id, category_update=category)
    if not updated:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return updated

@app.delete("/categories/{category_id}", status_code=204)
def delete_category_endpoint(category_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_category(db=db, category_id=category_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return None