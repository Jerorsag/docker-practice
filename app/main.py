from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Gestor de Tareas")


# ---------- Schemas ----------

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool

    model_config = {"from_attributes": True}


# ---------- Endpoints ----------

@app.get("/")
def root():
    return {"message": "Gestor de Tareas API funcionando"}


@app.get("/tasks", response_model=List[TaskResponse])
def listar_tareas(db: Session = Depends(get_db)):
    return db.query(models.Task).all()


@app.post("/tasks", response_model=TaskResponse, status_code=201)
def crear_tarea(tarea: TaskCreate, db: Session = Depends(get_db)):
    db_tarea = models.Task(title=tarea.title, description=tarea.description)
    db.add(db_tarea)
    db.commit()
    db.refresh(db_tarea)
    return db_tarea


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def obtener_tarea(task_id: int, db: Session = Depends(get_db)):
    tarea = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not tarea:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return tarea


@app.delete("/tasks/{task_id}", status_code=204)
def eliminar_tarea(task_id: int, db: Session = Depends(get_db)):
    tarea = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not tarea:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    db.delete(tarea)
    db.commit()


# Parte 5 - Endpoint adicional: actualizar tarea
@app.put("/tasks/{task_id}", response_model=TaskResponse)
def actualizar_tarea(task_id: int, datos: TaskUpdate, db: Session = Depends(get_db)):
    tarea = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not tarea:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    if datos.title is not None:
        tarea.title = datos.title
    if datos.description is not None:
        tarea.description = datos.description
    if datos.completed is not None:
        tarea.completed = datos.completed
    db.commit()
    db.refresh(tarea)
    return tarea
