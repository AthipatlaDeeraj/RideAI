from fastapi import APIRouter, Depends, HTTPException, Query, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.database import get_database
from app.middleware.auth import get_current_admin
from app.services.llm_service import call_llm
from app.schemas.admin import (
    AnalyticsOverviewResponse,
    AnalyticsSummaryResponse,
    AskAIRequest,
    AIResponse
)

router = APIRouter(prefix="/admin/analytics", tags=["Admin Analytics"])

@router.get("/overview", response_model=AnalyticsOverviewResponse)
async def get_analytics_overview(
    days: int = Query(7, ge=1, le=365),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get comprehensive analytics overview"""
    start_date = datetime.utcnow() - timedelta(days=days)
    previous_start_date = datetime.utcnow() - timedelta(days=days*2)
    
    # --- KPI Calculations ---
    
    # Current period metrics
    current_rides = await db.rides.count_documents({
        "created_at": {"$gte": start_date}
    })
    
    current_revenue_pipe = [
        {"$match": {"status": "completed", "completed_at": {"$gte": start_date}}},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}}}
    ]
    current_rev_res = await db.rides.aggregate(current_revenue_pipe).to_list(1)
    current_revenue = current_rev_res[0]["total"] if current_rev_res else 0
    
    # Previous period metrics (for change calculation)
    prev_rides = await db.rides.count_documents({
        "created_at": {"$gte": previous_start_date, "$lt": start_date}
    })
    
    prev_revenue_pipe = [
        {"$match": {
            "status": "completed", 
            "completed_at": {"$gte": previous_start_date, "$lt": start_date}
        }},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}}}
    ]
    prev_rev_res = await db.rides.aggregate(prev_revenue_pipe).to_list(1)
    prev_revenue = prev_rev_res[0]["total"] if prev_rev_res else 0
    
    # Calculate percentage changes
    rides_change = ((current_rides - prev_rides) / prev_rides * 100) if prev_rides > 0 else 100
    revenue_change = ((current_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 100
    
    # Active users in period
    active_users = await db.users.count_documents({
        "last_login": {"$gte": start_date}
    })
    
    # --- Charts Data ---
    
    # Daily Revenue Trend
    daily_pipe = [
        {"$match": {"status": "completed", "completed_at": {"$gte": start_date}}},
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$completed_at"}},
            "revenue": {"$sum": "$fare"},
            "rides": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    daily_data = await db.rides.aggregate(daily_pipe).to_list(days + 1)
    
    # Create a map of existing data
    daily_map = {d["_id"]: d for d in daily_data}
    
    # Generate all dates in the range to fill gaps
    revenue_trend = []
    
    # Normalize start_date to beginning of day for iteration
    iter_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = datetime.utcnow()
    
    # Loop until we reach tomorrow's date (to include today fully)
    while iter_date <= end_date:
        date_str = iter_date.strftime("%Y-%m-%d")
        
        if date_str in daily_map:
            d = daily_map[date_str]
            revenue_trend.append({"date": date_str, "revenue": d["revenue"], "rides": d["rides"]})
        else:
            revenue_trend.append({"date": date_str, "revenue": 0, "rides": 0})
            
        iter_date += timedelta(days=1)
    
    # Hourly Data (Today)
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    hourly_pipe = [
        {"$match": {"created_at": {"$gte": today_start}}},
        {"$group": {
            "_id": {"$hour": "$created_at"},
            "rides": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    hourly_res = await db.rides.aggregate(hourly_pipe).to_list(24)
    # Fill missing hours
    hourly_map = {d["_id"]: d["rides"] for d in hourly_res}
    hourly_data = [{"hour": f"{h:02d}:00", "rides": hourly_map.get(h, 0)} for h in range(24)]
    
    # Ride Type Distribution
    type_pipe = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {
            "_id": "$ride_type",
            "count": {"$sum": 1}
        }}
    ]
    type_res = await db.rides.aggregate(type_pipe).to_list(10)
    total_types = sum(d["count"] for d in type_res)
    
    colors = ["#0088FE", "#00C49F", "#FFBB28", "#FF8042"]
    ride_type_data = []
    for i, d in enumerate(type_res):
        ride_type_data.append({
            "name": d["_id"].capitalize(),
            "count": d["count"],
            "value": round((d["count"] / total_types * 100), 1) if total_types > 0 else 0,
            "color": colors[i % len(colors)]
        })
        
    # User Growth (Mock data as user creation date might not span 6 months in dev)
    # In production, aggregate users by created_at month
    user_growth_data = [
        {"month": "Jan", "customers": 120, "drivers": 20},
        {"month": "Feb", "customers": 250, "drivers": 45},
        {"month": "Mar", "customers": 400, "drivers": 80},
        {"month": "Apr", "customers": 580, "drivers": 110},
        {"month": "May", "customers": 790, "drivers": 140},
        {"month": "Jun", "customers": 1050, "drivers": 180},
    ]

    # Driver Performance (using rating)
    # Group drivers by rating ranges
    performance_ranges = [
        {"min": 4.5, "max": 5.1, "name": "Excellent (4.5+)", "color": "#10b981"},
        {"min": 4.0, "max": 4.5, "name": "Good (4.0-4.5)", "color": "#3b82f6"},
        {"min": 3.0, "max": 4.0, "name": "Average (3.0-4.0)", "color": "#f59e0b"},
        {"min": 0.0, "max": 3.0, "name": "Poor (<3.0)", "color": "#ef4444"},
    ]
    
    driver_performance = []
    for rng in performance_ranges:
        count = await db.users.count_documents({
            "role": "driver",
            "rating": {"$gte": rng["min"], "$lt": rng["max"]}
        })
        driver_performance.append({
            "name": rng["name"],
            "drivers": count,
            "color": rng["color"]
        })
        
    # Summary Stats
    avg_fare_pipe = [
        {"$match": {"status": "completed", "completed_at": {"$gte": start_date}}},
        {"$group": {
            "_id": None, 
            "avg_fare": {"$avg": "$fare"},
            "avg_dist": {"$avg": "$distance_km"}
        }}
    ]
    avg_res = await db.rides.aggregate(avg_fare_pipe).to_list(1)
    
    comp_rate = (
        (await db.rides.count_documents({"status": "completed", "completed_at": {"$gte": start_date}})) / 
        (current_rides if current_rides > 0 else 1) * 100
    )
    
    return {
        "kpi": {
            "total_revenue": current_revenue,
            "total_rides": current_rides,
            "active_users": active_users,
            "avg_wait_time": 4.5,  # Mock for now
            "revenue_change": revenue_change,
            "rides_change": rides_change
        },
        "revenue_trend": revenue_trend,
        "hourly_data": hourly_data,
        "ride_type_data": ride_type_data,
        "driver_performance": driver_performance,
        "user_growth_data": user_growth_data,
        "summary": {
            "completion_rate": round(comp_rate, 1),
            "avg_distance": round(avg_res[0]["avg_dist"], 1) if avg_res else 0,
            "avg_fare": round(avg_res[0]["avg_fare"], 0) if avg_res else 0
        }
    }

@router.get("/summary", response_model=AnalyticsSummaryResponse)
async def get_analytics_summary(
    days: int = Query(7, ge=1, le=365),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get AI-generated textual summary of analytics"""
    from app.services.ai.admin_llm_assistant import generate_daily_summary
    
    summary = await generate_daily_summary(db, days)
    return {"summary": summary}

@router.post("/ask", response_model=AIResponse)
async def ask_analytics_ai(
    request: AskAIRequest,
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Ask AI questions about the data"""
    from app.services.ai.admin_llm_assistant import generate_admin_insight
    
    answer = await generate_admin_insight(request.question, db, request.days)
    return {"answer": answer}
