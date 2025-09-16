from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import file_routes, script_routes, download_routes

app = FastAPI(title="Script Executor API", version="1.0.0")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(file_routes.router, prefix="/files", tags=["Files"])
app.include_router(script_routes.router, prefix="/scripts", tags=["Scripts"])
app.include_router(download_routes.router)

@app.get("/")
async def root():
    return {"message": "Script Executor API is running"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
