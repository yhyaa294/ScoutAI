from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from backend.database import engine, Base, get_db, AsyncSessionLocal
from backend.models import ScrapeJob, JobStatus, User, Transaction, TransactionStatus
from backend.schemas import ScrapeJobCreate, ScrapeJobResponse, SearchQuery, PaymentRequest, PaymentResponse
from backend.services.brain import parse_user_intent
from backend.services.scraper import fetch_html
from backend.app.services.ai_service import generate_extraction # Updated import path
from backend.services.midtrans_service import create_midtrans_transaction
from backend.app.routers import scrape # Import the new router
from contextlib import asynccontextmanager
import uuid
import logging
import os
from fastapi import Request, status

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Background Task for Scraping
async def process_scrape_job(job_id: uuid.UUID):
# ... (rest of the function remains the same)

    """
    Background task to handle the scraping and AI extraction process.
    """
    async with AsyncSessionLocal() as db:
        try:
            logger.info(f"Starting job {job_id}")
            
            # Retrieve job
            result = await db.execute(select(ScrapeJob).where(ScrapeJob.id == job_id))
            job = result.scalars().first()
            
            if not job:
                logger.error(f"Job {job_id} not found")
                return

            # Update status to processing
            job.status = JobStatus.processing
            await db.commit()

            # 1. Scrape the URL
            content = await fetch_html(str(job.url))
            
            if content.startswith("Error:"):
                 job.status = JobStatus.failed
                 job.result_data = {"error": content}
                 logger.error(f"Job {job_id} failed during scraping: {content}")
            else:
                # 2. Extract data using AI
                # We assume content is good if it doesn't start with "Error:"
                data = await extract_data(content, job.prompt)
                
                job.result_data = data
                job.status = JobStatus.completed
                logger.info(f"Job {job_id} completed successfully")
        
        except Exception as e:
            logger.exception(f"Unexpected error processing job {job_id}")
            # If db session is still valid, try to save error
            try:
                job.status = JobStatus.failed
                job.result_data = {"error": str(e)}
                await db.commit()
            except Exception as db_e:
                logger.error(f"Failed to update job status to failed: {db_e}")
        
        finally:
            await db.commit()

# Lifespan context for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables (for dev)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified")
    
    yield
    
    # Shutdown: Dispose engine
    await engine.dispose()
    logger.info("Database engine disposed")

app = FastAPI(
    title="ScoutAI API",
    description="Backend for AI-Powered Web Scraper",
    version="0.1.0",
    lifespan=lifespan
)

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the new scrape router
app.include_router(scrape.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Welcome to ScoutAI Backend"}

@app.post("/analyze")
def analyze_request(search: SearchQuery):
    """
    The Brain Endpoint:
    Receives natural language, returns structured intent.
    """
    structured_intent = parse_user_intent(search.query)
    return {
        "status": "success",
        "brain_output": structured_intent,
        "message": "Intent analyzed successfully"
    }

@app.post("/scrape", response_model=ScrapeJobResponse)
async def create_scrape_job(job: ScrapeJobCreate, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """
    Create a new scraping job.
    Initializes the job in 'pending' state and triggers a background task.
    """
    new_job = ScrapeJob(
        url=str(job.url), # Convert HttpUrl to string
        prompt=job.prompt,
        status=JobStatus.pending
    )
    db.add(new_job)
    await db.commit()
    await db.refresh(new_job)
    
    # Trigger background task
    background_tasks.add_task(process_scrape_job, new_job.id)
    
    return new_job

from typing import List
from sqlalchemy import desc

@app.get("/jobs", response_model=List[ScrapeJobResponse])
async def get_jobs(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    """
    Get a list of scraping jobs.
    """
    result = await db.execute(
        select(ScrapeJob)
        .order_by(desc(ScrapeJob.created_at))
        .offset(skip)
        .limit(limit)
    )
    jobs = result.scalars().all()
    return jobs

@app.get("/jobs/{job_id}", response_model=ScrapeJobResponse)
async def get_job_status(job_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """
    Get the status and result of a scraping job.
    """
    result = await db.execute(select(ScrapeJob).where(ScrapeJob.id == job_id))
    job = result.scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.post("/create-transaction", response_model=PaymentResponse)
async def create_payment(payment: PaymentRequest, db: AsyncSession = Depends(get_db)):
    """
    Initiates a payment transaction with Midtrans.
    """
    # 1. Check if user exists (create dummy if not for MVP)
    result = await db.execute(select(User).where(User.id == payment.user_id))
    user = result.scalars().first()
    
    if not user:
         # Create a new user if not found (Auto-registration for this MVP)
         user = User(id=payment.user_id, email=f"{payment.user_id}@example.com")
         db.add(user)
         await db.commit()

    # 2. Create unique Order ID
    order_id = f"ORDER-{uuid.uuid4()}"

    # 3. Call Midtrans
    try:
        snap_response = create_midtrans_transaction(
            order_id=order_id,
            amount=payment.amount,
            user_id=str(payment.user_id)
        )
        
        # 4. Save Transaction to DB
        new_txn = Transaction(
            user_id=user.id,
            order_id=order_id,
            amount=payment.amount,
            status=TransactionStatus.pending,
            payment_token=snap_response['token'],
            payment_url=snap_response['redirect_url']
        )
        db.add(new_txn)
        await db.commit()

        return PaymentResponse(
            token=snap_response['token'],
            redirect_url=snap_response['redirect_url'],
            order_id=order_id
        )

    except Exception as e:
        logger.error(f"Midtrans Error: {e}")
        raise HTTPException(status_code=500, detail="Payment gateway error")

@app.post("/payment-notification")
async def payment_notification(request: Request, db: AsyncSession = Depends(get_db)):
    """
    Webhook to receive payment status updates from Midtrans.
    """
    try:
        notification = await request.json()
        
        order_id = notification.get("order_id")
        transaction_status = notification.get("transaction_status")
        fraud_status = notification.get("fraud_status")
        
        logger.info(f"Received notification for order: {order_id}, status: {transaction_status}")

        # Find transaction
        result = await db.execute(select(Transaction).where(Transaction.order_id == order_id))
        txn = result.scalars().first()

        if not txn:
            logger.error(f"Transaction not found: {order_id}")
            return {"status": "error", "message": "Transaction not found"}

        # Determine new status based on Midtrans rules
        new_status = TransactionStatus.pending
        
        if transaction_status == 'capture':
            if fraud_status == 'challenge':
                new_status = TransactionStatus.pending
            else:
                new_status = TransactionStatus.success
        elif transaction_status == 'settlement':
            new_status = TransactionStatus.success
        elif transaction_status in ['cancel', 'deny', 'expire']:
            new_status = TransactionStatus.failed
        elif transaction_status == 'pending':
            new_status = TransactionStatus.pending

        # Update Transaction Status
        if txn.status != new_status:
            txn.status = new_status
            
            # If success, add credits to user
            if new_status == TransactionStatus.success:
                user_result = await db.execute(select(User).where(User.id == txn.user_id))
                user = user_result.scalars().first()
                if user:
                    # Logic: 1000 IDR = 1 Credit (Example)
                    credits_to_add = int(txn.amount / 1000)
                    user.credits += credits_to_add
                    logger.info(f"Added {credits_to_add} credits to user {user.id}")

            await db.commit()

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Webhook Error: {e}")
        return {"status": "error", "message": str(e)}
