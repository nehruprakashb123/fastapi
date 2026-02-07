from fastapi import FastAPI
import models
from database import engine
from routers import auth, todos, admin, users

app = FastAPI()

models.Base.metadata.create_all(bind=engine)  # Create the database tables
app.include_router(auth.router)  # Include the auth router
app.include_router(todos.router)  # Include the todos router
app.include_router(admin.router)  # Include the admin router
app.include_router(users.router) # Include the users router