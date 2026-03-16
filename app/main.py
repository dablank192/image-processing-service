from fastapi import FastAPI
from app.api.router import api_router
from app.db.database import create_db_and_table
from app.db.storage import bucket
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded


limiter = Limiter(key_func= get_remote_address)

app = FastAPI(
    title= "image-processing-service",
    version= "v1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_router)

@app.on_event("startup")
def on_startup():
    create_db_and_table()
    bucket()