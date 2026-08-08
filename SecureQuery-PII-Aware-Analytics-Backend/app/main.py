from fastapi import FastAPI

from db.session import Base
from db.session import engine

from fastapi import FastAPI

from api.auth import router as auth_router
from api.upload import router as upload_router
from api.qa import router as qa_router

app = FastAPI(
    title="Secure, PII-Aware Data Q&A Service"
)


Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(upload_router)
app.include_router(qa_router)