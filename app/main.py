# Entry point. Run from the project root with: fastapi dev app/main.py
# Tables are created and changed by Alembic migrations, not here.
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import post, user, auth, vote




app = FastAPI()

# Frontends allowed to call this API from a browser
origins = [
    "http://localhost:5173",   # Vite (React / Vue)
    "http://localhost:3000",   # Create React App / Next.js
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
    # allow_credentials=True,    only needed if the frontend uses cookies for auth, which it doesn't
)

# Plug in each router (its routes and its group in /docs)
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

@app.get("/")
def root():
    return {"message": "Welcome to my API!!!!!!!"}
