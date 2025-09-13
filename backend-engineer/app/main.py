from fastapi import FastAPI
from app.database import database, engine
from app.models import Base
from app.routers import users, projects, tasks

app = FastAPI(title="Task Management API")

Base.metadata.create_all(bind=engine)

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)

@app.get("/")
async def root():
    return {"message": "Task Management API is running"}
