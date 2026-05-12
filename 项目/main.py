from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.endpoints import router
from db.database import engine, Base
from config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Multi-Agent Customer Service System",
    description="A multi-agent intelligent customer service system with routing, knowledge retrieval, dialogue management, ticket creation, and emotion analysis capabilities. Designed to handle high-volume daily requests with approximately 10 million token consumption.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Multi-Agent Customer Service System API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG
    )
