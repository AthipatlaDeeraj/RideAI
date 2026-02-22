# API Testing Commands

## Health Check
curl http://localhost:8001/health

## Root Endpoint (Full Health)
curl http://localhost:8001/

## Chat - Single Message
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"How do I create an account?\"}"

## Chat - With Session ID
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"What payment methods do you accept?\", \"session_id\": \"test-session-123\"}"

## Get Conversation History
curl http://localhost:8001/chat/history/test-session-123

## Clear Conversation
curl -X POST http://localhost:8001/chat/clear/test-session-123

## Get Statistics
curl http://localhost:8001/stats

## Sample Questions to Ask

### Account & Registration
- "How do I create an account?"
- "Is there a fee to create an account?"
- "How do I reset my password?"
- "What documents do I need to become a driver?"

### Booking Rides
- "How do I book a ride?"
- "What vehicle types are available?"
- "Can I schedule a ride in advance?"

### Pricing
- "How is the fare calculated?"
- "What payment methods do you accept?"
- "What is surge pricing?"
- "Can I get a fare estimate?"

### Safety
- "How do you ensure rider safety?"
- "What is the OTP verification process?"
- "Can I share my trip details?"

### Policies
- "What is the cancellation policy?"
- "How long does it take to receive a refund?"
- "What is your privacy policy?"
- "What are the driver requirements?"

## PowerShell (Windows)
# For PowerShell, use this format:

# Health Check
Invoke-RestMethod -Uri "http://localhost:8001/health" -Method Get

# Chat
$body = @{
    message = "How do I book a ride?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8001/chat" -Method Post -Body $body -ContentType "application/json"

# With Session ID
$body = @{
    message = "What about payments?"
    session_id = "test-session-123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8001/chat" -Method Post -Body $body -ContentType "application/json"
