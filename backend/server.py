from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import jwt
from passlib.context import CryptContext
import base64
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Database connection - MongoDB pour développement local, PostgreSQL pour production
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL and DATABASE_URL.startswith('postgresql'):
    # Production avec PostgreSQL
    import asyncpg
    from databases import Database
    import sqlalchemy as sa
    from sqlalchemy.ext.declarative import declarative_base
    
    database = Database(DATABASE_URL)
    
    # SQLAlchemy setup
    Base = declarative_base()
    metadata = sa.MetaData()
    
    # Define tables
    users_table = sa.Table(
        'users',
        metadata,
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('email', sa.String, unique=True, nullable=False),
        sa.Column('hashed_password', sa.String, nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False)
    )
    
    image_generations_table = sa.Table(
        'image_generations',
        metadata,
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('user_id', sa.String, nullable=False),
        sa.Column('prompt', sa.Text, nullable=False),
        sa.Column('image_base64', sa.Text, nullable=False),
        sa.Column('model', sa.String, nullable=False),
        sa.Column('size', sa.String, nullable=False),
        sa.Column('style', sa.String, nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False)
    )
    
    USE_POSTGRESQL = True
else:
    # Développement local avec MongoDB
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'imagegendb')]
    USE_POSTGRESQL = False

# JWT and password settings
SECRET_KEY = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Initialize OpenAI Image Generation
image_gen = OpenAIImageGeneration(api_key=os.environ.get('EMERGENT_LLM_KEY'))

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ImageGeneration(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    prompt: str
    image_base64: str
    model: str = "gpt-image-1"
    size: str = "1024x1024"
    style: str = "natural"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc) + timedelta(hours=24))

class ImageGenerationRequest(BaseModel):
    prompt: str
    model: str = "gpt-image-1"
    size: str = "1024x1024"
    style: str = "natural"

class Token(BaseModel):
    access_token: str
    token_type: str

# Helper functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
    
    if USE_POSTGRESQL:
        query = users_table.select().where(users_table.c.email == email)
        user = await database.fetch_one(query)
        if user is None:
            raise credentials_exception
        return User(**dict(user))
    else:
        user = await db.users.find_one({"email": email})
        if user is None:
            raise credentials_exception
        return User(**user)

def prepare_for_mongo(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data

# Database startup
@app.on_event("startup")
async def startup():
    if USE_POSTGRESQL:
        await database.connect()
        # Create tables if they don't exist
        engine = sa.create_engine(DATABASE_URL)
        metadata.create_all(engine)

@app.on_event("shutdown")
async def shutdown():
    if USE_POSTGRESQL:
        await database.disconnect()
    else:
        client.close()

# Auth routes
@api_router.post("/auth/register", response_model=Token)
async def register(user: UserCreate):
    if USE_POSTGRESQL:
        # PostgreSQL version
        query = users_table.select().where(users_table.c.email == user.email)
        existing_user = await database.fetch_one(query)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        hashed_password = get_password_hash(user.password)
        new_user = User(email=user.email, hashed_password=hashed_password)
        
        query = users_table.insert().values(
            id=new_user.id,
            email=new_user.email,
            hashed_password=new_user.hashed_password,
            created_at=new_user.created_at
        )
        await database.execute(query)
    else:
        # MongoDB version
        existing_user = await db.users.find_one({"email": user.email})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        hashed_password = get_password_hash(user.password)
        new_user = User(email=user.email, hashed_password=hashed_password)
        user_dict = prepare_for_mongo(new_user.dict())
        await db.users.insert_one(user_dict)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/auth/login", response_model=Token)
async def login(user: UserLogin):
    if USE_POSTGRESQL:
        query = users_table.select().where(users_table.c.email == user.email)
        db_user = await database.fetch_one(query)
        if not db_user or not verify_password(user.password, db_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
    else:
        db_user = await db.users.find_one({"email": user.email})
        if not db_user or not verify_password(user.password, db_user["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Image generation routes
@api_router.post("/generate-image")
async def generate_image(request: ImageGenerationRequest, current_user: User = Depends(get_current_user)):
    try:
        # Generate image using OpenAI
        images = await image_gen.generate_images(
            prompt=request.prompt,
            model=request.model,
            number_of_images=1
        )
        
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
            
            # Save to database
            image_record = ImageGeneration(
                user_id=current_user.id,
                prompt=request.prompt,
                image_base64=image_base64,
                model=request.model,
                size=request.size,
                style=request.style
            )
            
            if USE_POSTGRESQL:
                query = image_generations_table.insert().values(
                    id=image_record.id,
                    user_id=image_record.user_id,
                    prompt=image_record.prompt,
                    image_base64=image_record.image_base64,
                    model=image_record.model,
                    size=image_record.size,
                    style=image_record.style,
                    created_at=image_record.created_at,
                    expires_at=image_record.expires_at
                )
                await database.execute(query)
            else:
                image_dict = prepare_for_mongo(image_record.dict())
                await db.image_generations.insert_one(image_dict)
            
            return {
                "id": image_record.id,
                "image_base64": image_base64,
                "prompt": request.prompt,
                "created_at": image_record.created_at
            }
        else:
            raise HTTPException(status_code=500, detail="No image was generated")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")

@api_router.get("/my-images")
async def get_my_images(current_user: User = Depends(get_current_user)):
    # Get images from last 24 hours
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=24)
    
    if USE_POSTGRESQL:
        query = image_generations_table.select().where(
            (image_generations_table.c.user_id == current_user.id) &
            (image_generations_table.c.expires_at > cutoff_time)
        ).order_by(image_generations_table.c.created_at.desc()).limit(50)
        
        images = await database.fetch_all(query)
        
        return [
            {
                "id": img.id,
                "prompt": img.prompt,
                "image_base64": img.image_base64,
                "created_at": img.created_at,
                "model": img.model,
                "size": img.size,
                "style": img.style
            }
            for img in images
        ]
    else:
        images = await db.image_generations.find({
            "user_id": current_user.id,
            "expires_at": {"$gt": cutoff_time.isoformat()}
        }).sort([("created_at", -1)]).to_list(50)
        
        return [
            {
                "id": img["id"],
                "prompt": img["prompt"],
                "image_base64": img["image_base64"],
                "created_at": img["created_at"],
                "model": img.get("model", "gpt-image-1"),
                "size": img.get("size", "1024x1024"),
                "style": img.get("style", "natural")
            }
            for img in images
        ]

@api_router.delete("/cleanup-expired")
async def cleanup_expired_images():
    # Remove images older than 24 hours
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=24)
    
    if USE_POSTGRESQL:
        query = image_generations_table.delete().where(
            image_generations_table.c.expires_at < cutoff_time
        )
        result = await database.execute(query)
        return {"deleted_count": result}
    else:
        result = await db.image_generations.delete_many({
            "expires_at": {"$lt": cutoff_time.isoformat()}
        })
        return {"deleted_count": result.deleted_count}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],  # Pour l'hébergement gratuit
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Health check
@app.get("/")
async def root():
    return {"message": "AI Image Generator API is running!"}