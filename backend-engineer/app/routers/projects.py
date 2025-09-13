from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas, auth, database
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

router = APIRouter(prefix="/projects", tags=["projects"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="users/login")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user_id(token: str = Depends(oauth2_scheme)):
    try:
        token_data = auth.decode_access_token(token)
        return token_data.user_id
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")

@router.post("/", response_model=schemas.ProjectOut)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    return crud.create_project(db, project, user_id)

@router.get("/", response_model=List[schemas.ProjectOut])
def read_projects(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    return crud.get_projects(db, user_id)

@router.get("/{project_id}", response_model=schemas.ProjectOut)
def read_project(project_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    db_project = crud.get_project(db, project_id, user_id)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    return db_project

@router.put("/{project_id}", response_model=schemas.ProjectOut)
def update_project(project_id: int, project: schemas.ProjectUpdate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    updated_project = crud.update_project(db, project_id, project, user_id)
    if not updated_project:
        raise HTTPException(status_code=404, detail="Project not found or you are not authorized")
    return updated_project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    success = crud.delete_project(db, project_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found or you are not authorized")
    return None
