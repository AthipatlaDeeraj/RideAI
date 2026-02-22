"""
AI-Powered Incident Analyzer using Azure OpenAI (Grok)
Converts raw incident signals into meaningful safety summaries
"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from openai import OpenAI
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class IncidentSummary(BaseModel):
    """Structured output for AI incident analysis"""
    summary: str = Field(description="Human-readable incident summary (2-3 sentences)")
    severity: str = Field(description="AI-assessed severity: low, medium, or high")
    recommended_action: str = Field(description="Specific action recommendation for admin")
    risk_factors: list[str] = Field(description="List of key risk factors identified")


class AIIncidentAnalyzer:
    """Uses Azure OpenAI (Grok) to generate AI-powered incident summaries"""
    
    def __init__(self):
        """Initialize the Azure OpenAI client"""
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        
        # Check if Azure OpenAI is configured
        if not all([endpoint, deployment, api_key]):
            print("⚠️  WARNING: Azure OpenAI credentials not found in environment")
            print("   AI summaries will use fallback mode")
            self.client = None
            self.deployment = None
        else:
            # Initialize Azure OpenAI client
            self.client = OpenAI(
                base_url=endpoint,
                api_key=api_key
            )
            self.deployment = deployment
            print(f"✅ Azure OpenAI initialized with {deployment}")
        
        # System prompt
        self.system_prompt = """You are an AI safety analyst for a ride-sharing platform. 
Analyze driver safety incidents and provide clear, actionable summaries for administrators.

Be concise, professional, and focus on safety implications.

You must respond with a valid JSON object with these exact fields:
- summary: string (2-3 sentences describing the incident)
- severity: string (one of: "low", "medium", "high")
- recommended_action: string (specific action for admin to take)
- risk_factors: array of strings (list of identified risk factors)

Example format:
{
  "summary": "Driver exhibited dangerous behavior...",
  "severity": "high",
  "recommended_action": "Immediate suspension and safety training required.",
  "risk_factors": ["Excessive speeding", "Low safety score"]
}"""
    
    async def analyze_rash_driving_incident(
        self,
        complaint_text: str,
        analysis_result: Dict,
        driver_history: Dict,
        driver_warned: bool,
        escalated: bool
    ) -> IncidentSummary:
        """Analyze a rash driving incident using AI"""
        if not self.client:
            return self._fallback_rash_driving_summary(
                complaint_text, analysis_result, driver_history, escalated
            )
        
        try:
            metrics = analysis_result.get("metrics", {})
            user_message = f"""Analyze this driver safety incident:

INCIDENT TYPE: Rash Driving

CUSTOMER COMPLAINT:
{complaint_text or "No specific complaint provided"}

TECHNICAL ANALYSIS:
- Sudden speed spikes: {metrics.get('sudden_spikes_count', 0)}
- Acceleration variance: {metrics.get('acceleration_variance', 0):.2f}
- Average speed: {metrics.get('average_speed_kmh', 0):.1f} km/h
- Maximum speed: {metrics.get('max_speed_kmh', 0):.1f} km/h

DRIVER HISTORY:
- Safety Score: {driver_history.get('safety_score', 0):.1f}/100
- Previous Warnings: {driver_history.get('total_warnings', 0)}
- Escalated: {"Yes" if escalated else "No"}

Provide JSON format response."""
            
            return await self._call_azure_openai(user_message)
        except Exception as e:
            print(f"⚠️  AI failed: {e}")
            return self._fallback_rash_driving_summary(complaint_text, analysis_result, driver_history, escalated)
    
    async def analyze_phone_usage_incident(
        self,
        detection_details: Dict,
        driver_history: Dict,
        driver_warned: bool,
        escalated: bool
    ) -> IncidentSummary:
        """Analyze a phone usage incident using AI"""
        if not self.client:
            return self._fallback_phone_usage_summary(detection_details, driver_history, escalated)
        
        try:
            rate = detection_details.get('detection_rate', 0)
            user_message = f"""Analyze this driver safety incident:

INCIDENT TYPE: Phone Usage While Driving

DETECTION: {rate:.1f}% detection rate
- Total samples: {detection_details.get('total_samples', 0)}
- Phone detections: {detection_details.get('phone_detections', 0)}

DRIVER HISTORY:
- Safety Score: {driver_history.get('safety_score', 0):.1f}/100
- Previous Warnings: {driver_history.get('total_warnings', 0)}
- Escalated: {"Yes" if escalated else "No"}

Provide JSON format response."""
            
            return await self._call_azure_openai(user_message)
        except Exception as e:
            print(f"⚠️  AI failed: {e}")
            return self._fallback_phone_usage_summary(detection_details, driver_history, escalated)
    
    async def _call_azure_openai(self, user_message: str) -> IncidentSummary:
        """Call Azure OpenAI and parse response"""
        if not self.client or not self.deployment:
            raise ValueError("Azure OpenAI client not initialized")
        
        completion = self.client.chat.completions.create(
            model=self.deployment,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        response_text = completion.choices[0].message.content
        if not response_text:
            raise ValueError("Empty response from Azure OpenAI")
        
        response_json = json.loads(response_text)
        return IncidentSummary(**response_json)
    
    def _fallback_rash_driving_summary(
        self,
        complaint_text: str,
        analysis_result: Dict,
        driver_history: Dict,
        escalated: bool
    ) -> IncidentSummary:
        """Fallback summary when AI is unavailable"""
        metrics = analysis_result.get("metrics", {})
        spikes = metrics.get("sudden_spikes_count", 0)
        severity = analysis_result.get("severity", "medium")
        
        summary = f"Driver reported for rash driving with {spikes} sudden speed spikes detected. "
        if complaint_text:
            summary += f"Customer complaint: {complaint_text[:100]}..."
        
        severity_level = "high" if escalated else severity
        action = "Immediate suspension required" if escalated else "Issue warning and monitor"
        
        factors = []
        if spikes > 5:
            factors.append("Multiple sudden speed changes")
        if metrics.get("max_speed_kmh", 0) > 100:
            factors.append("Excessive speeding")
        if driver_history.get("safety_score", 100) < 70:
            factors.append("Low safety score")
        
        return IncidentSummary(
            summary=summary,
            severity=severity_level,
            recommended_action=action,
            risk_factors=factors or ["Rash driving behavior"]
        )
    
    def _fallback_phone_usage_summary(
        self,
        detection_details: Dict,
        driver_history: Dict,
        escalated: bool
    ) -> IncidentSummary:
        """Fallback summary when AI is unavailable"""
        rate = detection_details.get("detection_rate", 0)
        summary = f"Driver detected using phone in {rate:.1f}% of monitored samples "
        summary += f"({detection_details.get('phone_detections', 0)} out of {detection_details.get('total_samples', 0)} samples)."
        
        severity_level = "high" if escalated else detection_details.get("severity", "medium")
        action = "Immediate suspension required" if escalated else "Issue warning"
        
        factors = ["Distracted driving"]
        if rate > 30:
            factors.append("High detection rate")
        if driver_history.get("safety_score", 100) < 70:
            factors.append("Poor safety record")
        
        return IncidentSummary(
            summary=summary,
            severity=severity_level,
            recommended_action=action,
            risk_factors=factors
        )


# Global instance
ai_analyzer = AIIncidentAnalyzer()
