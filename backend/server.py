from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Email configuration
SMTP_HOST = os.environ.get('SMTP_HOST', '')
SMTP_PORT = os.environ.get('SMTP_PORT', '')
SMTP_USERNAME = os.environ.get('SMTP_USERNAME', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
NOTIFICATION_EMAIL = os.environ.get('NOTIFICATION_EMAIL', '')

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Contact Form Models
class ContactSubmissionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=10, max_length=5000)
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower().strip()
    
    @field_validator('message')
    @classmethod
    def validate_message(cls, v):
        if not v.strip():
            raise ValueError('Message cannot be empty')
        if len(v.strip()) < 10:
            raise ValueError('Message must be at least 10 characters')
        return v.strip()


class ContactSubmission(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    message: str
    read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ContactResponse(BaseModel):
    success: bool
    message: str
    data: Optional[ContactSubmission] = None


class ContactListResponse(BaseModel):
    success: bool
    data: List[ContactSubmission]
    total: int

class StatusCheckCreate(BaseModel):
    client_name: str


# Email sending function
def send_email_notification(name: str, email: str, message: str):
    """
    Send email notification when a new contact form is submitted.
    """
    # Check if email is configured (not placeholder)
    if not SMTP_HOST or SMTP_HOST == "falcon@9898":
        logger.warning("Email not configured - skipping notification. Replace 'falcon@9898' in .env with actual SMTP credentials.")
        return False
    
    try:
        # Create email content
        subject = f"New Portfolio Contact: {name}"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #0a0a0b 0%, #1a1a1b 100%); padding: 30px; border-radius: 16px;">
                <h1 style="color: #00ff88; margin-bottom: 20px;">New Contact Form Submission</h1>
                
                <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                    <p style="color: #888; margin: 0 0 5px 0; font-size: 12px; text-transform: uppercase;">From</p>
                    <p style="color: #fff; margin: 0; font-size: 18px; font-weight: bold;">{name}</p>
                </div>
                
                <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                    <p style="color: #888; margin: 0 0 5px 0; font-size: 12px; text-transform: uppercase;">Email</p>
                    <p style="color: #00ff88; margin: 0; font-size: 16px;">
                        <a href="mailto:{email}" style="color: #00ff88; text-decoration: none;">{email}</a>
                    </p>
                </div>
                
                <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius: 12px;">
                    <p style="color: #888; margin: 0 0 10px 0; font-size: 12px; text-transform: uppercase;">Message</p>
                    <p style="color: #fff; margin: 0; font-size: 15px; line-height: 1.6; white-space: pre-wrap;">{message}</p>
                </div>
                
                <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.1);">
                    <p style="color: #666; font-size: 12px; margin: 0;">
                        This email was sent from your portfolio contact form.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        plain_body = f"""
        New Contact Form Submission
        
        From: {name}
        Email: {email}
        
        Message:
        {message}
        
        ---
        This email was sent from your portfolio contact form.
        """
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = SMTP_USERNAME
        msg['To'] = NOTIFICATION_EMAIL
        msg['Reply-To'] = email
        
        # Attach both plain text and HTML versions
        msg.attach(MIMEText(plain_body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))
        
        # Send email
        with smtplib.SMTP(SMTP_HOST, int(SMTP_PORT)) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
        
        logger.info(f"Email notification sent successfully to {NOTIFICATION_EMAIL}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email notification: {str(e)}")
        return False

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


# Contact Form Endpoints
@api_router.post("/contact", response_model=ContactResponse, status_code=201)
async def create_contact_submission(input: ContactSubmissionCreate, background_tasks: BackgroundTasks):
    """
    Submit a contact form message.
    Stores the submission in the database and sends email notification.
    """
    try:
        # Create the submission object
        submission = ContactSubmission(
            name=input.name,
            email=input.email,
            message=input.message
        )
        
        # Convert to dict for MongoDB
        doc = submission.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        
        # Insert into database
        await db.contact_submissions.insert_one(doc)
        
        logger.info(f"New contact submission from: {input.email}")
        
        # Send email notification in background (won't block the response)
        background_tasks.add_task(
            send_email_notification,
            input.name,
            input.email,
            input.message
        )
        
        return ContactResponse(
            success=True,
            message="Message sent successfully! I'll get back to you within 24-48 hours.",
            data=submission
        )
    except Exception as e:
        logger.error(f"Error creating contact submission: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to send message. Please try again.")


@api_router.get("/contact", response_model=ContactListResponse)
async def get_contact_submissions():
    """
    Retrieve all contact form submissions.
    """
    try:
        submissions = await db.contact_submissions.find({}, {"_id": 0}).to_list(1000)
        
        # Convert ISO string timestamps back to datetime objects
        for submission in submissions:
            if isinstance(submission.get('created_at'), str):
                submission['created_at'] = datetime.fromisoformat(submission['created_at'])
        
        # Sort by created_at descending (newest first)
        submissions.sort(key=lambda x: x.get('created_at', datetime.min), reverse=True)
        
        return ContactListResponse(
            success=True,
            data=submissions,
            total=len(submissions)
        )
    except Exception as e:
        logger.error(f"Error fetching contact submissions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch submissions")


@api_router.patch("/contact/{submission_id}/read")
async def mark_submission_read(submission_id: str):
    """
    Mark a contact submission as read.
    """
    try:
        result = await db.contact_submissions.update_one(
            {"id": submission_id},
            {"$set": {"read": True}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Submission not found")
        
        return {"success": True, "message": "Submission marked as read"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating submission: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update submission")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()