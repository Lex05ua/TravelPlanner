from typing import List, Optional

import requests
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from . import models, schemas

AIC_BASE_URL = "https://api.artic.edu/api/v1"

def validate_place_exists_in_aic(external_id: int) -> None:
    url = f"{AIC_BASE_URL}/artworks/{external_id}"
    try:
        resp = requests.get(url, timeout=5)
    except requests.RequestException:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to reach Art Institute API",
        )

    if resp.status_code == 404:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Place with external_id={external_id} does not exist in Art Institute API",
        )
    if not resp.ok:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Art Institute API error",
        )

def update_project_completion_status(db: Session, project: models.Project) -> None:
    if not project.places:
        project.is_completed = False
    else:
        project.is_completed = all(p.visited for p in project.places)
    db.add(project)
    db.commit()
    db.refresh(project)


def ensure_project_can_be_deleted(project: models.Project):
    if any(p.visited for p in project.places):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Project cannot be deleted because it has visited places",
        )


def ensure_project_place_limit(db: Session, project_id: int):
    count = (
        db.query(models.ProjectPlace)
        .filter(models.ProjectPlace.project_id == project_id)
        .count()
    )
    if count >= 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project already has maximum of 10 places",
        )


def ensure_place_not_duplicate(
    db: Session, project_id: int, external_id: int
):
    exists = (
        db.query(models.ProjectPlace)
        .filter(
            models.ProjectPlace.project_id == project_id,
            models.ProjectPlace.external_id == external_id,
        )
        .first()
    )
    if exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This place is already added to the project",
        )


def create_project(
    db: Session, project_in: schemas.ProjectCreate
) -> models.Project:
    project = models.Project(
        name=project_in.name,
        description=project_in.description,
        start_date=project_in.start_date,
    )
    db.add(project)
    db.flush()  # тут получаем id

    places_payload = project_in.places

    for place in places_payload:
        ensure_project_place_limit(db, project.id)
        ensure_place_not_duplicate(db, project.id, place.external_id)
        validate_place_exists_in_aic(place.external_id)

        db_place = models.ProjectPlace(
            project_id=project.id,
            external_id=place.external_id,
            notes=place.notes,
            visited=False,
        )
        db.add(db_place)

    db.commit()
    db.refresh(project)
    update_project_completion_status(db, project)
    db.refresh(project)
    return project


def list_projects(
    db: Session, is_completed: Optional[bool], skip: int, limit: int
) -> List[models.Project]:
    query = db.query(models.Project)
    if is_completed is not None:
        query = query.filter(models.Project.is_completed == is_completed)
    return query.offset(skip).limit(limit).all()


def get_project(db: Session, project_id: int) -> models.Project:
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def update_project(
    db: Session, project_id: int, project_in: schemas.ProjectUpdate
) -> models.Project:
    project = get_project(db, project_id)

    if project_in.name is not None:
        project.name = project_in.name
    if project_in.description is not None:
        project.description = project_in.description
    if project_in.start_date is not None:
        project.start_date = project_in.start_date

    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    project = get_project(db, project_id)
    ensure_project_can_be_deleted(project)
    db.delete(project)
    db.commit()


def add_place_to_project(
    db: Session, project_id: int, place_in: schemas.PlaceCreate
) -> models.ProjectPlace:
    project = get_project(db, project_id)

    ensure_project_place_limit(db, project_id)
    ensure_place_not_duplicate(db, project_id, place_in.external_id)
    validate_place_exists_in_aic(place_in.external_id)

    db_place = models.ProjectPlace(
        project_id=project_id,
        external_id=place_in.external_id,
        notes=place_in.notes,
        visited=False,
    )
    db.add(db_place)
    db.commit()
    db.refresh(db_place)

    update_project_completion_status(db, project)
    return db_place


def list_places_for_project(
    db: Session, project_id: int
) -> List[models.ProjectPlace]:
    project = get_project(db, project_id)
    return project.places


def get_place_in_project(
    db: Session, project_id: int, place_id: int
) -> models.ProjectPlace:
    place = (
        db.query(models.ProjectPlace)
        .filter(
            models.ProjectPlace.project_id == project_id,
            models.ProjectPlace.id == place_id,
        )
        .first()
    )
    if not place:
        raise HTTPException(status_code=404, detail="Place not found in project")
    return place


def update_place_in_project(
    db: Session, project_id: int, place_id: int, place_in: schemas.PlaceUpdate
) -> models.ProjectPlace:
    project = get_project(db, project_id)
    place = get_place_in_project(db, project_id, place_id)

    if place_in.notes is not None:
        place.notes = place_in.notes
    if place_in.visited is not None:
        place.visited = place_in.visited

    db.add(place)
    db.commit()
    db.refresh(place)

    update_project_completion_status(db, project)
    return place
