import json
from typing import Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.services.llm_service import call_llm
from datetime import datetime, timedelta

LLM_SYSTEM_PROMPT = (
    "You are an analytics assistant for a ride platform.\n"
    "Explain trends clearly and concisely to admin users.\n"
    "Avoid long answers. Focus on insights.\n"
    "IMPORTANT FORMATTING RULES:\n"
    "- Always use Indian Rupee symbol (₹) instead of dollar ($).\n"
    "- Always use 'km' (kilometers) for distance, never 'units'.\n"
    "- 'total_rides' refers to completed rides only.\n"
    "- Use the exact numbers provided in the analytics data.\n"
    "- For revenue/rides change: use prev_revenue, prev_rides, revenue_change_pct, rides_change_pct when answering comparison questions (e.g. 'how much did revenue increase today')."
)

async def fetch_analytics_summary(db: AsyncIOMotorDatabase, days: int = 1) -> dict:
    """
    Fetch analytics summary matching the same logic as /analytics/overview endpoint.
    Includes previous period data so AI can answer comparison questions (e.g. revenue % change).
    """
    now = datetime.utcnow()
    start_date = now - timedelta(days=days)
    prev_start_date = start_date - timedelta(days=days)  # Previous period of same length
    
    # Current period: completed rides only (matching visualization)
    revenue_pipeline = [
        {"$match": {"status": "completed", "created_at": {"$gte": start_date}}},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}, "count": {"$sum": 1}}}
    ]
    cursor = db.rides.aggregate(revenue_pipeline)
    revenue_result = await cursor.to_list(length=1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0
    total_rides = revenue_result[0]["count"] if revenue_result else 0  # Completed rides only
    
    # Previous period (for % change and AI comparison answers)
    prev_pipeline = [
        {"$match": {"status": "completed", "created_at": {"$gte": prev_start_date, "$lt": start_date}}},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}, "count": {"$sum": 1}}}
    ]
    cursor = db.rides.aggregate(prev_pipeline)
    prev_result = await cursor.to_list(length=1)
    prev_revenue = prev_result[0]["total"] if prev_result else 0
    prev_rides = prev_result[0]["count"] if prev_result else 0
    revenue_change_pct = ((total_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else (0 if total_revenue == 0 else 100)
    rides_change_pct = ((total_rides - prev_rides) / prev_rides * 100) if prev_rides > 0 else (0 if total_rides == 0 else 100)
    
    # All rides count (for completion rate calculation)
    all_rides_count = await db.rides.count_documents({"created_at": {"$gte": start_date}})
    completed_rides_count = total_rides
    completion_rate = (completed_rides_count / all_rides_count * 100) if all_rides_count > 0 else 0
    
    # Average distance (from completed rides)
    distance_pipeline = [
        {"$match": {"status": "completed", "created_at": {"$gte": start_date}, "distance_km": {"$exists": True}}},
        {"$group": {"_id": None, "avg_distance": {"$avg": "$distance_km"}}}
    ]
    cursor = db.rides.aggregate(distance_pipeline)
    distance_result = await cursor.to_list(length=1)
    avg_distance = distance_result[0]["avg_distance"] if distance_result else 0
    
    # Average fare (from completed rides)
    avg_fare = total_revenue / completed_rides_count if completed_rides_count > 0 else 0
    
    # Top vehicle type (from all rides in period)
    vehicle_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {"_id": "$vehicle_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 1}
    ]
    cursor = db.rides.aggregate(vehicle_pipeline)
    vehicle_result = await cursor.to_list(length=1)
    top_vehicle_type = vehicle_result[0]["_id"] if vehicle_result else None
    
    # Peak hour - Use the EXACT SAME logic as visualization (TODAY's data, IST timezone, 3-hour windows)
    # This matches the hourly chart which shows "Rides by Hour (Today)"
    from pytz import timezone
    import pytz
    utc_tz = pytz.UTC
    ist_tz = timezone('Asia/Kolkata')
    
    # now is naive UTC
    now_utc = utc_tz.localize(now) if now.tzinfo is None else now
    now_ist = now_utc.astimezone(ist_tz)
    today_start_ist = now_ist.replace(hour=0, minute=0, second=0, microsecond=0)
    today_start_utc = today_start_ist.astimezone(utc_tz).replace(tzinfo=None)
    
    # Fetch all rides for today
    today_rides = await db.rides.find({"created_at": {"$gte": today_start_utc}}).to_list(length=1000)
    
    # Group by hour in IST timezone (matching live monitor display)
    hourly_map = {}
    for ride in today_rides:
        created_at_utc = ride.get("created_at")
        if created_at_utc:
            # Convert UTC to IST
            if created_at_utc.tzinfo is None:
                created_at_utc = utc_tz.localize(created_at_utc)
            created_at_ist = created_at_utc.astimezone(ist_tz)
            hour_ist = created_at_ist.hour
            hourly_map[hour_ist] = hourly_map.get(hour_ist, 0) + 1
    
    # Build hourly data with 3-hour windows (IST timezone) - EXACT same as visualization
    hourly_labels = ["12 AM", "3 AM", "6 AM", "9 AM", "12 PM", "3 PM", "6 PM", "9 PM"]
    hourly_hours = [0, 3, 6, 9, 12, 15, 18, 21]
    
    # Calculate rides for each 3-hour window (EXACT same as visualization)
    window_rides = []
    for i, hour in enumerate(hourly_hours):
        rides_count = sum(hourly_map.get(h, 0) for h in range(hour, min(hour + 3, 24)))
        window_rides.append({"hour": hour, "label": hourly_labels[i], "rides": rides_count})
    
    # Find peak window (matching visualization)
    peak_window = max(window_rides, key=lambda x: x["rides"]) if window_rides and any(w["rides"] > 0 for w in window_rides) else None
    peak_hour = peak_window["label"] if peak_window else None
    
    return {
        "total_rides": total_rides,
        "completed_rides": completed_rides_count,
        "all_rides": all_rides_count,
        "completion_rate": round(completion_rate, 1),
        "avg_distance": round(avg_distance, 1),
        "avg_fare": round(avg_fare, 0),
        "total_revenue": round(total_revenue, 0),
        "prev_revenue": round(prev_revenue, 0),
        "prev_rides": prev_rides,
        "revenue_change_pct": round(revenue_change_pct, 1),
        "rides_change_pct": round(rides_change_pct, 1),
        "top_vehicle_type": top_vehicle_type,
        "peak_hour": peak_hour,
        "revenue_today": round(total_revenue, 0),
        "period_days": days
    }

async def generate_admin_insight(question: str, db: AsyncIOMotorDatabase, days: int = 1) -> str:
    try:
        analytics = await fetch_analytics_summary(db, days)
        analytics_json = json.dumps(analytics, ensure_ascii=False)
        user_prompt = f"Analytics Data:\n{analytics_json}\n\nAdmin Question:\n{question}\n\nExplain insights clearly."
        llm_response = await call_llm(
            system_prompt=LLM_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            max_tokens=200
        )
        answer = llm_response.strip()
        if len(answer) > 400:
            answer = answer[:400] + '...'
        return answer
    except ValueError as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Configuration error: {str(e)}", exc_info=True)
        return "Sorry, the AI service is not properly configured. Please check the API key settings."
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error generating admin insight: {str(e)}", exc_info=True)
        error_msg = str(e).lower()
        if "api key" in error_msg or "authorization" in error_msg:
            return "Sorry, there's an issue with the AI service authentication. Please check the API configuration."
        elif "network" in error_msg or "timeout" in error_msg:
            return "Sorry, I couldn't connect to the AI service. Please check your internet connection and try again."
        else:
            return "Sorry, I couldn't generate an insight due to an internal error. Please try again later."

async def generate_daily_summary(db: AsyncIOMotorDatabase, days: int = 1) -> str:
    """Generate an automatic daily summary of analytics"""
    try:
        analytics = await fetch_analytics_summary(db, days)
        analytics_json = json.dumps(analytics, ensure_ascii=False)
        user_prompt = (
            f"Analytics Data:\n{analytics_json}\n\n"
            "Generate a concise daily summary highlighting key insights, trends, and notable changes. "
            "Focus on the most important metrics like ride volume, revenue, completion rate, and peak hours. "
            "Keep it brief and actionable."
        )
        llm_response = await call_llm(
            system_prompt=LLM_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            max_tokens=250  # Increased to prevent cutoff
        )
        summary = llm_response.strip()
        # Smart truncation: only truncate at sentence boundaries, not mid-word
        if len(summary) > 400:
            # Find the last complete sentence before 400 chars
            truncated = summary[:400]
            last_period = truncated.rfind('.')
            last_exclamation = truncated.rfind('!')
            last_question = truncated.rfind('?')
            last_sentence_end = max(last_period, last_exclamation, last_question)
            if last_sentence_end > 200:  # Only truncate if we have a reasonable sentence
                summary = summary[:last_sentence_end + 1]
            else:
                summary = truncated + '...'
        return summary
    except ValueError as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Configuration error: {str(e)}", exc_info=True)
        return "Welcome! I'm your analytics assistant. Ask me anything about your ride data."
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error generating daily summary: {str(e)}", exc_info=True)
        error_msg = str(e).lower()
        if "api key" in error_msg or "authorization" in error_msg:
            return "Welcome! I'm your analytics assistant. Ask me anything about your ride data."
        elif "network" in error_msg or "timeout" in error_msg:
            return "Welcome! I'm your analytics assistant. Ask me anything about your ride data."
        else:
            return "Welcome! I'm your analytics assistant. Ask me anything about your ride data."
