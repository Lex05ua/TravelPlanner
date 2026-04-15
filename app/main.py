from typing import List, Optional

from fastapi import FastAPI, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import database, models, schemas, crud

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="Travel Planner",
    description="Test assessment: travel projects + places using Art Institute of Chicago API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.post(
    "/projects",
    response_model=schemas.ProjectOut,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    project_in: schemas.ProjectCreate,
    db: Session = Depends(database.get_db),
):
    return crud.create_project(db, project_in)


@app.get("/projects", response_model=List[schemas.ProjectOut])
def list_projects(
    db: Session = Depends(database.get_db),
    is_completed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
):
    return crud.list_projects(db, is_completed, skip, limit)


@app.get("/projects/{project_id}", response_model=schemas.ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(database.get_db),
):
    return crud.get_project(db, project_id)


@app.patch("/projects/{project_id}", response_model=schemas.ProjectOut)
def update_project(
    project_id: int,
    project_in: schemas.ProjectUpdate,
    db: Session = Depends(database.get_db),
):
    return crud.update_project(db, project_id, project_in)


@app.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(database.get_db),
):
    crud.delete_project(db, project_id)
    return None


# ---------- Places ----------


@app.post(
    "/projects/{project_id}/places",
    response_model=schemas.PlaceInProject,
    status_code=status.HTTP_201_CREATED,
)
def add_place_to_project(
    project_id: int,
    place_in: schemas.PlaceCreate,
    db: Session = Depends(database.get_db),
):
    return crud.add_place_to_project(db, project_id, place_in)


@app.get(
    "/projects/{project_id}/places",
    response_model=List[schemas.PlaceInProject],
)
def list_places_for_project(
    project_id: int,
    db: Session = Depends(database.get_db),
):
    return crud.list_places_for_project(db, project_id)


@app.get(
    "/projects/{project_id}/places/{place_id}",
    response_model=schemas.PlaceInProject,
)
def get_place_in_project(
    project_id: int,
    place_id: int,
    db: Session = Depends(database.get_db),
):
    return crud.get_place_in_project(db, project_id, place_id)


@app.patch(
    "/projects/{project_id}/places/{place_id}",
    response_model=schemas.PlaceInProject,
)
def update_place_in_project(
    project_id: int,
    place_id: int,
    place_in: schemas.PlaceUpdate,
    db: Session = Depends(database.get_db),
):
    return crud.update_place_in_project(db, project_id, place_id, place_in)
