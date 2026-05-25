from fastapi import FastAPI
from app.routes.home import router as home_router
from app.routes.symptoms import router as symptoms_router
from app.routes.summary import router as summary_router
from app.routes.trends import router as trends_router
from app.routes.reports import router as reports_router
from app.database import Base, engine
import app.models

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(home_router)
app.include_router(symptoms_router)
app.include_router(summary_router)
app.include_router(trends_router)
app.include_router(reports_router)