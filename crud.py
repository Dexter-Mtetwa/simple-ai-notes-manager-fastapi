from sqlmodel import select
from models import Note
from database import get_session

def create_note(session, title, content):
    note = Note(title=title, content=content)
    session.add(note)
    session.commit()
    session.refresh(note)
    return note

def list_notes(session):
    return session.exec(select(Note)).all()

def get_note(session, note_id):
    return session.get(Note, note_id)

# def update_note(session, note_id, title, content):
#     note = session.get(Note, note_id)
#     if note:
#         note.title = title
#         note.content = content
#         session.commit()
#         session.refresh(note)
#     return note

# def delete_note(session, note_id):
#     note = session.get(Note, note_id)
#     if note:
#         session.delete(note)
#         session.commit()
#     return note
