from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import pandas as pd
from io import StringIO

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = ""
    is_completed: bool = False
    time_spent: int = 0  # in seconds
    timer_type: str = "stopwatch"  # "stopwatch" or "timer"
    timer_duration: Optional[int] = None  # for countdown timer in seconds
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    timer_type: str = "stopwatch"
    timer_duration: Optional[int] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    timer_type: Optional[str] = None
    timer_duration: Optional[int] = None
    time_spent: Optional[int] = None
    is_completed: Optional[bool] = None

class Session(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    tasks: List[str] = []  # task IDs
    current_task_index: int = 0
    is_active: bool = False
    is_paused: bool = False
    total_time: int = 0  # in seconds
    break_duration: int = 300  # 5 minutes default
    work_duration: int = 1500  # 25 minutes default
    pomodoro_enabled: bool = True
    hyperfocus_mode: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

class SessionCreate(BaseModel):
    name: str
    break_duration: Optional[int] = 300
    work_duration: Optional[int] = 1500
    pomodoro_enabled: Optional[bool] = True

class SessionUpdate(BaseModel):
    name: Optional[str] = None
    current_task_index: Optional[int] = None
    is_active: Optional[bool] = None
    is_paused: Optional[bool] = None
    total_time: Optional[int] = None
    break_duration: Optional[int] = None
    work_duration: Optional[int] = None
    pomodoro_enabled: Optional[bool] = None
    hyperfocus_mode: Optional[bool] = None

class TimeEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    task_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: int = 0  # in seconds
    timer_type: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Session endpoints
@api_router.post("/sessions", response_model=Session)
async def create_session(session_data: SessionCreate):
    session_dict = session_data.dict()
    session_obj = Session(**session_dict)
    await db.sessions.insert_one(session_obj.dict())
    return session_obj

@api_router.get("/sessions", response_model=List[Session])
async def get_sessions():
    sessions = await db.sessions.find().sort("created_at", -1).to_list(1000)
    return [Session(**session) for session in sessions]

@api_router.get("/sessions/{session_id}", response_model=Session)
async def get_session(session_id: str):
    session = await db.sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return Session(**session)

@api_router.patch("/sessions/{session_id}", response_model=Session)
async def update_session(session_id: str, session_data: SessionUpdate):
    update_dict = {k: v for k, v in session_data.dict().items() if v is not None}
    
    if not update_dict:
        session = await db.sessions.find_one({"id": session_id})
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return Session(**session)
    
    result = await db.sessions.update_one({"id": session_id}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = await db.sessions.find_one({"id": session_id})
    return Session(**session)

@api_router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    result = await db.sessions.delete_one({"id": session_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Also delete related tasks and time entries
    await db.tasks.delete_many({"session_id": session_id})
    await db.time_entries.delete_many({"session_id": session_id})
    
    return {"message": "Session deleted successfully"}

# Task endpoints
@api_router.post("/sessions/{session_id}/tasks", response_model=Task)
async def create_task(session_id: str, task_data: TaskCreate):
    # Verify session exists
    session = await db.sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    task_dict = task_data.dict()
    task_obj = Task(**task_dict)
    await db.tasks.insert_one(task_obj.dict())
    
    # Add task to session
    await db.sessions.update_one(
        {"id": session_id},
        {"$push": {"tasks": task_obj.id}}
    )
    
    return task_obj

@api_router.get("/sessions/{session_id}/tasks", response_model=List[Task])
async def get_session_tasks(session_id: str):
    session = await db.sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    task_ids = session.get("tasks", [])
    tasks = []
    for task_id in task_ids:
        task = await db.tasks.find_one({"id": task_id})
        if task:
            tasks.append(Task(**task))
    
    return tasks

@api_router.get("/tasks/{task_id}", response_model=Task)
async def get_task(task_id: str):
    task = await db.tasks.find_one({"id": task_id})
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return Task(**task)

@api_router.patch("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: str, task_data: TaskUpdate):
    update_dict = {k: v for k, v in task_data.dict().items() if v is not None}
    
    # If marking as completed, set completed_at
    if update_dict.get("is_completed"):
        update_dict["completed_at"] = datetime.utcnow()
    
    if not update_dict:
        task = await db.tasks.find_one({"id": task_id})
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return Task(**task)
    
    result = await db.tasks.update_one({"id": task_id}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = await db.tasks.find_one({"id": task_id})
    return Task(**task)

@api_router.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    result = await db.tasks.delete_one({"id": task_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Remove from any sessions
    await db.sessions.update_many({}, {"$pull": {"tasks": task_id}})
    # Delete related time entries
    await db.time_entries.delete_many({"task_id": task_id})
    
    return {"message": "Task deleted successfully"}

# Time tracking endpoints
@api_router.post("/time-entries", response_model=TimeEntry)
async def create_time_entry(session_id: str, task_id: str, timer_type: str = "stopwatch"):
    time_entry = TimeEntry(
        session_id=session_id,
        task_id=task_id,
        start_time=datetime.utcnow(),
        timer_type=timer_type
    )
    await db.time_entries.insert_one(time_entry.dict())
    return time_entry

@api_router.patch("/time-entries/{entry_id}")
async def end_time_entry(entry_id: str):
    end_time = datetime.utcnow()
    entry = await db.time_entries.find_one({"id": entry_id})
    if not entry:
        raise HTTPException(status_code=404, detail="Time entry not found")
    
    start_time = entry["start_time"]
    duration = int((end_time - start_time).total_seconds())
    
    await db.time_entries.update_one(
        {"id": entry_id},
        {"$set": {"end_time": end_time, "duration": duration}}
    )
    
    # Update task time_spent
    await db.tasks.update_one(
        {"id": entry["task_id"]},
        {"$inc": {"time_spent": duration}}
    )
    
    return {"message": "Time entry completed", "duration": duration}

@api_router.get("/sessions/{session_id}/time-entries", response_model=List[TimeEntry])
async def get_session_time_entries(session_id: str):
    entries = await db.time_entries.find({"session_id": session_id}).to_list(1000)
    return [TimeEntry(**entry) for entry in entries]

# Export functionality
@api_router.get("/sessions/{session_id}/export")
async def export_session_data(session_id: str):
    session = await db.sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get tasks and time entries
    task_ids = session.get("tasks", [])
    tasks = []
    for task_id in task_ids:
        task = await db.tasks.find_one({"id": task_id})
        if task:
            tasks.append(task)
    
    time_entries = await db.time_entries.find({"session_id": session_id}).to_list(1000)
    
    # Create DataFrame
    export_data = []
    for task in tasks:
        task_entries = [entry for entry in time_entries if entry["task_id"] == task["id"]]
        total_time = sum(entry.get("duration", 0) for entry in task_entries)
        
        export_data.append({
            "Task": task["title"],
            "Description": task.get("description", ""),
            "Timer Type": task.get("timer_type", "stopwatch"),
            "Status": "Completed" if task.get("is_completed") else "Incomplete",
            "Total Time (minutes)": round(total_time / 60, 2),
            "Total Time (seconds)": total_time,
            "Created At": task["created_at"].strftime("%Y-%m-%d %H:%M:%S"),
            "Completed At": task["completed_at"].strftime("%Y-%m-%d %H:%M:%S") if task.get("completed_at") else ""
        })
    
    df = pd.DataFrame(export_data)
    
    # Convert to CSV string
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_content = csv_buffer.getvalue()
    
    return {
        "session_name": session["name"],
        "total_tasks": len(tasks),
        "completed_tasks": len([t for t in tasks if t.get("is_completed")]),
        "total_time": session.get("total_time", 0),
        "csv_data": csv_content
    }

# Dashboard endpoint
@api_router.get("/sessions/{session_id}/dashboard")
async def get_session_dashboard(session_id: str):
    session = await db.sessions.find_one({"id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    task_ids = session.get("tasks", [])
    tasks = []
    for task_id in task_ids:
        task = await db.tasks.find_one({"id": task_id})
        if task:
            tasks.append(Task(**task))
    
    time_entries_raw = await db.time_entries.find({"session_id": session_id}).to_list(1000)
    time_entries = [TimeEntry(**entry) for entry in time_entries_raw]
    
    completed_tasks = [t for t in tasks if t.is_completed]
    total_time = sum(entry.duration for entry in time_entries)
    
    return {
        "session": Session(**session),
        "total_tasks": len(tasks),
        "completed_tasks": len(completed_tasks),
        "remaining_tasks": len(tasks) - len(completed_tasks),
        "total_time": total_time,
        "average_time_per_task": total_time / len(completed_tasks) if completed_tasks else 0,
        "tasks": tasks,
        "time_entries": time_entries
    }

# Basic routes
@api_router.get("/")
async def root():
    return {"message": "ADHD Task Manager API"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()