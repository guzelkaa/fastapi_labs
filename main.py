from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from database.connection import initialize_database, Database
from models.events import Event
from routes.users import user_router
from routes.events import event_router
from config import settings
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    await initialize_database()
    yield


app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

templates = Jinja2Templates(directory="templates")

app.include_router(user_router, prefix="/user")
app.include_router(event_router, prefix="/event")


@app.get("/")
async def home(request: Request):
    event_db = Database(Event)
    events = await event_db.get_all()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"events": events}
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)