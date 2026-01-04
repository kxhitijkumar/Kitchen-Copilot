import asyncio
import sys
import uvicorn
from fastapi import FastAPI
from app.api import query
from app.db.postgres import init_db

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

app = FastAPI(title="KitchenCoPilot")

@app.on_event("startup")
def startup():
    init_db()
    print("KitchenCoPilot System Ready.")

app.include_router(query.router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)