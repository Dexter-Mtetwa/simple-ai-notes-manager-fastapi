from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session
from dotenv import load_dotenv
from openai import OpenAI
import os
import asyncio

from models import Note
from database import init_db, get_session
from crud import create_note, list_notes, get_note

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI(title="AI Notes Manager")
init_db()

@app.post("/notes")
async def add_note(note: Note, session: Session = Depends(get_session)):
    created = create_note(session, note.title, note.content)
    return {"id": created.id, "title": created.title}

@app.get("/notes")
async def get_notes(session: Session = Depends(get_session)):
    notes = list_notes(session)
    return notes

@app.get("/notes/{note_id}/summarize")
async def summarize_note(note_id: int, session: Session = Depends(get_session)):
    note = get_note(session, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        lambda: client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": f"Summarize this note:\n{note.content}"
                }
            ]
        )
    )

    summary_text = response.choices[0].message.content
    return {"summary": summary_text}


@app.post("/notes/search")
async def search_notes(query: dict, session: Session = Depends(get_session)):
    all_notes = list_notes(session)
    combined_text = "\n".join([f"{n.title}: {n.content}" for n in all_notes])
    user_query = query.get("query", "")

    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        lambda: client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Here are all notes:\n{combined_text}\n\n"
                        f"Question: {user_query}"
                    )
                }
            ]
        )
    )

    answer_text = response.choices[0].message.content
    return {"answer": answer_text}
