from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

entries = []

class EntryEvent(BaseModel):
    count: int
    gate: str

@app.get("/")
def root():
    return {"message": "Stampede Risk API running"}

@app.post("/entry")
def log_entry(event: EntryEvent):
    entries.append(event.dict())
    return {"status": "logged", "events": len(entries)}

@app.get("/status")
def get_status():
    total = sum(e["count"] for e in entries)
    return {
        "total_in_venue": total,
        "entries": entries
    }