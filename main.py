from fastapi import FastAPI
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient

app = FastAPI()

# MongoDB connection
MONGO_URL = "mongodb+srv://duaasaleh912_db_user:Mongo12345@cluster0.9rjyzs7.mongodb.net/studentsDB?retryWrites=true&w=majority"
client = AsyncIOMotorClient(MONGO_URL)
db = client.studentsDB
collection = db.messages

@app.get("/")
async def root():
    return {"message": "Welcome to the FastAPI REST API!"}

@app.get("/add_message")
async def add_message(
    message: str,
    subject: Optional[str] = None,
    class_name: Optional[str] = None
):
    document = {
        "message": message,
        "subject": subject,
        "class_name": class_name
    }
    await collection.insert_one(document)
    return {"status": "Message stored successfully"}

@app.get("/messages")
async def get_messages():
    messages = []
    async for doc in collection.find():
        doc["_id"] = str(doc["_id"])
        messages.append(doc)
    return {"messages": messages}

@app.get("/analyze")
async def analyze(group_by: Optional[str] = None):
    if group_by in ["subject", "class_name"]:
        pipeline = [
            {"$group": {"_id": f"${group_by}", "count": {"$sum": 1}}}
        ]
        result = []
        async for doc in collection.aggregate(pipeline):
            result.append(doc)
        return {"grouped_by": group_by, "result": result}

    total = await collection.count_documents({})
    return {"total_messages": total}
