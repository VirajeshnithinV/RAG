from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas, auth, database
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

router = APIRouter(prefix="/tasks", tags=["tasks"])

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

@router.post("/", response_model=schemas.TaskOut)
def create_task(task: schemas.TaskCreate, project_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    # Optionally check ownership of project to user before creation
    return crud.create_task(db, task, project_id)

@router.get("/", response_model=List[schemas.TaskOut])
def read_tasks(project_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    return crud.get_tasks(db, project_id)

@router.get("/{task_id}", response_model=schemas.TaskOut)
def read_task(task_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    updated_task = crud.update_task(db, task_id, task)
    if not updated_task:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    success = crud.delete_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return None
