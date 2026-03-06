from fastapi import FastAPI
from database import engine
import models

# This line tells SQLAlchemy to create all tables defined in models.py
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Tables created successfully!"}