from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from src.config import settings
from src.database.connection import init_db
from src.database.seed_data import seed_initial_data
from src.api.routes import router as api_router
from src.scheduler.task_scheduler import SystemScheduler

scheduler_instance = SystemScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize Database Tables
    print("[Startup] Initializing Database Schema...")
    await init_db()

    # 2. Seed Initial Countries, Currencies, Providers
    print("[Startup] Seeding initial sovereign currencies & providers...")
    await seed_initial_data()

    # 3. Initial rate fetch & detection
    print("[Startup] Performing initial rate collection...")
    try:
        await scheduler_instance.collect_frankfurter_job()
        await scheduler_instance.collect_exchangerate_api_job()
        await scheduler_instance.collect_bluelytics_job()
        await scheduler_instance.collect_dolarapi_job()
        await scheduler_instance.run_detection_cycle()
    except Exception as e:
        print(f"[Startup Warning] Could not complete initial fetch: {e}")

    # 4. Start background scheduler
    scheduler_instance.start()

    yield

    # Shutdown
    print("[Shutdown] Stopping System Scheduler...")
    scheduler_instance.scheduler.shutdown()


app = FastAPI(
    title=settings.APP_NAME,
    description="نظام الاستخبارات العالمي لمراقبة العملات واكتشاف الانهيارات النقدية وفريق وكلاء الذكاء الاصطناعي",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.scheduler = scheduler_instance

# Health check endpoint (useful for Render / UptimeRobot keep-alive)
@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

# Include API Routes
app.include_router(api_router, prefix="/api")

# Static files for modern RTL Dashboard
static_dir = Path("./static")
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
