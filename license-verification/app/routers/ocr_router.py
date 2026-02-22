"""
FastAPI routes for driver license OCR verification
"""
import os
import shutil
from datetime import datetime
from typing import Literal, cast
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from ..models import OCRValidationResult, OCRStatusResponse
from ..services import OCRService, ValidationService, LangChainExplainer
from ..config import UPLOAD_DIR
from ..database import get_database


router = APIRouter(prefix="/driver", tags=["Driver License Verification"])

# Lazy initialization of services (initialized on first use)
ocr_service = None
validation_service = None
langchain_explainer = None


def get_ocr_service():
    """Get or create OCR service singleton"""
    global ocr_service
    if ocr_service is None:
        print("[ROUTER] =====================================")
        print("[ROUTER] Initializing OCR service for the first time...")
        print("[ROUTER] =====================================")
        from ..services import OCRService
        ocr_service = OCRService()
        print(f"[ROUTER] OCR service client: {ocr_service.client}")
        print("[ROUTER] =====================================")
    return ocr_service


def get_validation_service():
    """Get or create validation service singleton"""
    global validation_service
    if validation_service is None:
        validation_service = ValidationService()
    return validation_service


def get_langchain_explainer():
    """Get or create LangChain explainer singleton"""
    global langchain_explainer
    if langchain_explainer is None:
        langchain_explainer = LangChainExplainer()
    return langchain_explainer


@router.post("/upload-license", response_model=OCRValidationResult)
async def upload_license(
    file: UploadFile = File(..., description="License image file (JPG/PNG)"),
    driver_id: str = Form(..., description="Driver ID from signup"),
    signup_name: str = Form(..., description="Name from driver signup")
):
    """
    Upload and verify driving license
    
    Process:
    1. Save uploaded image
    2. Extract text using Azure OCR
    3. Validate license (expiry, number, name)
    4. Generate friendly message using LangChain
    5. Store result
    6. Return verification status
    """
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image (JPG, PNG, etc.)"
            )
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{driver_id}_{timestamp}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"📁 Saved license image: {file_path}")
        
        # Step 1: Extract text using OCR
        print(f"🔍 Running OCR on {filename}...")
        ocr_result = await get_ocr_service().extract_text_from_image(file_path)
        
        print(f"🔧 DEBUG - OCR Result: {ocr_result}")
        
        extracted_text = ocr_result.get("extracted_text", "")
        confidence = ocr_result.get("confidence", 0.0)
        
        if not extracted_text:
            error_detail = ocr_result.get("error", "Could not extract text from image. Please upload a clear image.")
            print(f"❌ OCR failed: {error_detail}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=error_detail
            )
        
        print(f"✅ OCR completed. Confidence: {confidence}")
        print(f"📄 Extracted text preview: {extracted_text[:200]}...")
        
        # Step 2: Validate license
        print(f"✅ Validating license...")
        validation_status, reason = get_validation_service().validate_license(
            extracted_text, signup_name
        )
        
        print(f"📊 Validation result: {validation_status}")
        if reason:
            print(f"📝 Reason: {reason}")
        
        # Step 3: Generate friendly message using LangChain
        print(f"🤖 Generating friendly message with LangChain...")
        ai_message = await get_langchain_explainer().generate_friendly_message(
            validation_status, reason or "Verification successful"
        )
        
        print(f"💬 AI Message: {ai_message}")
        
        # Step 4: Create result
        # Cast validation_status to proper Literal type for type checker
        status_literal = cast(Literal['verified', 'failed', 'pending'], validation_status)
        
        result = OCRValidationResult(
            status=status_literal,
            reason=reason,
            ai_message=ai_message,
            extracted_text=extracted_text,
            confidence=confidence,
            verified_at=datetime.now() if validation_status == "verified" else None
        )
        
        # Step 5: Store result in MongoDB
        db = await get_database()
        ocr_collection = db["ocr_results"]
        
        ocr_doc = {
            "driver_id": driver_id,
            "status": validation_status,
            "reason": reason,
            "ai_message": ai_message,
            "verified_at": result.verified_at,
            "image_path": file_path,
            "extracted_text": extracted_text,
            "confidence": confidence,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Upsert (insert or update)
        await ocr_collection.update_one(
            {"driver_id": driver_id},
            {"$set": ocr_doc},
            upsert=True
        )
        
        print(f"✅ Stored OCR result in MongoDB for driver {driver_id}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error processing license: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing license: {str(e)}"
        )


@router.get("/ocr-status/{driver_id}", response_model=OCRStatusResponse)
async def get_ocr_status(driver_id: str):
    """
    Get OCR verification status for a driver
    
    Returns stored OCR result including status and AI message from MongoDB
    """
    db = await get_database()
    ocr_collection = db["ocr_results"]
    
    # Query MongoDB for OCR result
    result = await ocr_collection.find_one({"driver_id": driver_id})
    
    if not result:
        # Return pending if no OCR done yet
        return OCRStatusResponse(
            driver_id=driver_id,
            ocr_status="pending",
            ocr_ai_message="License verification pending. Please upload your driving license."
        )
    
    return OCRStatusResponse(
        driver_id=driver_id,
        ocr_status=result["status"],
        ocr_reason=result.get("reason"),
        ocr_ai_message=result["ai_message"],
        ocr_verified_at=result.get("verified_at"),
        ocr_extracted_text=result.get("extracted_text"),
        ocr_confidence=result.get("confidence")
    )


@router.delete("/reset-ocr/{driver_id}")
async def reset_ocr_status(driver_id: str):
    """
    Reset OCR status for a driver (for testing)
    """
    db = await get_database()
    ocr_collection = db["ocr_results"]
    
    result = await ocr_collection.delete_one({"driver_id": driver_id})
    
    if result.deleted_count > 0:
        return {"message": f"OCR status reset for driver {driver_id}"}
    else:
        return {"message": f"No OCR data found for driver {driver_id}"}
