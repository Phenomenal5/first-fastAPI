# Entry point. Run from the project root with: fastapi dev app/main.py
# Tables are created and changed by Alembic migrations, not here.
from fastapi import FastAPI
from .routers import post, user, auth, vote




app = FastAPI()

# Plug in each router (its routes and its group in /docs)
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

@app.get("/")
def root():
    return {"message": "Welcome to my API!!!!!!!"}
