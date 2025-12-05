from sqlalchemy import Column, String, Enum, DateTime, JSON, func, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum
from backend.database import Base

class JobStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"

class ScrapeJob(Base):
    __tablename__ = "scrape_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(String, nullable=False, index=True)
    prompt = Column(Text, nullable=False) # Changed to Text for longer prompts
    status = Column(Enum(JobStatus), default=JobStatus.pending, index=True)
    result_data = Column(JSON, nullable=True, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    credits = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TransactionStatus(str, enum.Enum):
    pending = "pending"
    success = "success"
    failed = "failed"
    expired = "expired"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    order_id = Column(String, unique=True, nullable=False) # Midtrans Order ID
    amount = Column(Integer, nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.pending)
    payment_token = Column(String, nullable=True)
    payment_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

