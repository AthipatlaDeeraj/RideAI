from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database import get_database
from typing import Dict, List, Optional
from datetime import datetime
import json
import asyncio

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        # Store active WebSocket connections by user ID and user type
        self.driver_connections: Dict[str, WebSocket] = {}
        self.customer_connections: Dict[str, WebSocket] = {}
    
    async def connect_driver(self, websocket: WebSocket, driver_id: str):
        """Connect a driver WebSocket"""
        await websocket.accept()
        self.driver_connections[driver_id] = websocket
    
    async def connect_customer(self, websocket: WebSocket, customer_id: str):
        """Connect a customer WebSocket"""
        await websocket.accept()
        self.customer_connections[customer_id] = websocket
    
    def disconnect_driver(self, driver_id: str):
        """Disconnect a driver WebSocket"""
        if driver_id in self.driver_connections:
            del self.driver_connections[driver_id]
    
    def disconnect_customer(self, customer_id: str):
        """Disconnect a customer WebSocket"""
        if customer_id in self.customer_connections:
            del self.customer_connections[customer_id]
    
    async def send_to_driver(self, driver_id: str, message: dict):
        """Send message to specific driver"""
        if driver_id in self.driver_connections:
            try:
                await self.driver_connections[driver_id].send_text(json.dumps(message))
            except:
                # Connection closed, remove from active connections
                self.disconnect_driver(driver_id)
    
    async def send_to_customer(self, customer_id: str, message: dict):
        """Send message to specific customer"""
        if customer_id in self.customer_connections:
            try:
                await self.customer_connections[customer_id].send_text(json.dumps(message))
            except:
                # Connection closed, remove from active connections
                self.disconnect_customer(customer_id)
    
    async def broadcast_to_drivers_in_area(self, latitude: float, longitude: float, radius_km: float, message: dict, exclude_driver_id: Optional[str] = None):
        """Broadcast message to drivers in specific area"""
        # For simplicity, broadcast to all drivers (in production, use geospatial filtering)
        for driver_id, websocket in self.driver_connections.items():
            if exclude_driver_id and driver_id == exclude_driver_id:
                continue
            await self.send_to_driver(driver_id, message)

manager = ConnectionManager()

@router.websocket("/ws/driver/{driver_id}")
async def websocket_endpoint_driver(
    websocket: WebSocket,
    driver_id: str,
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """WebSocket connection for drivers to receive real-time notifications"""
    try:
        await manager.connect_driver(websocket, driver_id)
        print(f"Driver {driver_id} connected to WebSocket")
        
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "location_update":
                # Update driver location in database
                await db.users.update_one(
                    {"_id": driver_id},
                    {
                        "$set": {
                            "current_location": {
                                "type": "Point",
                                "coordinates": [message["longitude"], message["latitude"]]
                            },
                            "last_location_update": datetime.utcnow()
                        }
                    }
                )
            
    except WebSocketDisconnect:
        manager.disconnect_driver(driver_id)
        print(f"Driver {driver_id} disconnected from WebSocket")
        
        # Update driver status to offline
        await db.users.update_one(
            {"_id": driver_id},
            {"$set": {"status": "offline", "last_seen": datetime.utcnow()}}
        )

@router.websocket("/ws/customer/{customer_id}")
async def websocket_endpoint_customer(
    websocket: WebSocket,
    customer_id: str
):
    """WebSocket connection for customers to receive real-time ride updates"""
    try:
        await manager.connect_customer(websocket, customer_id)
        print(f"Customer {customer_id} connected to WebSocket")
        
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back or handle customer messages if needed
            
    except WebSocketDisconnect:
        manager.disconnect_customer(customer_id)
        print(f"Customer {customer_id} disconnected from WebSocket")

# Export manager for use in other modules
websocket_manager = manager