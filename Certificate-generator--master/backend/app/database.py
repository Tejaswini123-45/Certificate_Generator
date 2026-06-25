from motor.motor_asyncio import AsyncIOMotorClient
from app.config import get_settings

settings = get_settings()

class Database:
    client: AsyncIOMotorClient = None
    
db = Database()

async def get_database():
    # Try real MongoDB first, fallback to mock if connection fails
    try:
        if db.client is None:
            await connect_to_mongo()
        return db.client[settings.database_name]
    except Exception:
        # Fallback to mock database for testing
        from app.database_mock import get_mock_database
        return await get_mock_database()

async def connect_to_mongo():
    try:
        db.client = AsyncIOMotorClient(settings.mongodb_url)
        # Test connection
        await db.client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas")
    except Exception as e:
        print(f"⚠️ MongoDB connection failed: {e}")
        print("🔄 Using mock database for testing")
        db.client = None
        raise

async def close_mongo_connection():
    if db.client:
        db.client.close()
        print("❌ Closed MongoDB connection")
