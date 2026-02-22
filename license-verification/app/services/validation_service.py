"""
License validation service with simple rule-based checks
"""
import re
from datetime import datetime
from typing import Dict, Tuple
from ..config import MIN_NAME_SIMILARITY, VALID_LICENSE_PATTERNS


class ValidationService:
    """Simple rule-based validation for driving licenses"""
    
    @staticmethod
    def validate_license(extracted_text: str, signup_name: str) -> Tuple[str, str]:
        """
        Perform basic validation on extracted license text
        
        Args:
            extracted_text: Text extracted from OCR
            signup_name: Name from driver signup
            
        Returns:
            Tuple of (status, reason)
            - status: "verified" or "failed"
            - reason: Explanation if failed, None if verified
        """
        text_upper = extracted_text.upper()
        
        # Check 1: License number pattern
        has_license_number = ValidationService._check_license_number(text_upper)
        if not has_license_number:
            return "failed", "License number not found or invalid format"
        
        # Check 2: Expiry date validation
        is_expired, expiry_reason = ValidationService._check_expiry(extracted_text)
        if is_expired:
            return "failed", expiry_reason
        
        # Check 3: Name similarity
        name_matches, name_reason = ValidationService._check_name_similarity(
            extracted_text, signup_name
        )
        if not name_matches:
            return "failed", name_reason
        
        # All checks passed
        return "verified", "All validation checks passed successfully"
    
    @staticmethod
    def _check_license_number(text: str) -> bool:
        """Check if license number pattern exists"""
        # Look for common license number patterns
        for pattern in VALID_LICENSE_PATTERNS:
            if pattern in text:
                # Check if followed by numbers/alphanumeric
                if re.search(rf"{pattern}[\s\-:]*[A-Z0-9]+", text):
                    return True
        
        # Also check for pure numeric patterns (some licenses)
        if re.search(r"\b\d{10,15}\b", text):
            return True
        
        return False
    
    @staticmethod
    def _check_expiry(text: str) -> Tuple[bool, str]:
        """Check if license is expired"""
        current_year = datetime.now().year
        
        # Look for "Valid Till", "Valid Until", "Expiry" etc.
        expiry_patterns = [
            r"valid\s+till[\s:]*(\d{2})[\/\-](\d{2})[\/\-](\d{4})",
            r"valid\s+until[\s:]*(\d{2})[\/\-](\d{2})[\/\-](\d{4})",
            r"expiry[\s:]*(\d{2})[\/\-](\d{2})[\/\-](\d{4})",
            r"expires[\s:]*(\d{2})[\/\-](\d{2})[\/\-](\d{4})",
        ]
        
        text_lower = text.lower()
        
        for pattern in expiry_patterns:
            match = re.search(pattern, text_lower)
            if match:
                # Extract year (last group)
                expiry_year = int(match.group(3))
                
                if expiry_year < current_year:
                    return True, f"License expired in {expiry_year}"
                else:
                    return False, ""
        
        # If no expiry date found, assume it needs manual review
        # For now, we'll be lenient and not fail
        return False, ""
    
    @staticmethod
    def _check_name_similarity(text: str, signup_name: str) -> Tuple[bool, str]:
        """
        Simple name similarity check
        Uses basic string matching (no fuzzy libraries)
        """
        text_upper = text.upper()
        signup_upper = signup_name.upper()
        
        # Split names into parts
        signup_parts = signup_upper.split()
        
        # Check if all signup name parts appear in OCR text
        matches = 0
        for part in signup_parts:
            if len(part) >= 2:  # Skip very short words
                if part in text_upper:
                    matches += 1
        
        similarity = matches / len(signup_parts) if signup_parts else 0
        
        if similarity >= MIN_NAME_SIMILARITY:
            return True, ""
        else:
            return False, f"Name on license doesn't match signup name (similarity: {similarity:.0%})"
    
    @staticmethod
    def extract_license_details(text: str) -> Dict[str, str]:
        """
        Extract key details from license text for display
        """
        details = {}
        
        # Extract license number
        for pattern in VALID_LICENSE_PATTERNS:
            match = re.search(rf"{pattern}[\s\-:]*([A-Z0-9\-]+)", text.upper())
            if match:
                details["license_number"] = match.group(1)
                break
        
        # Extract name (line after "Name:")
        name_match = re.search(r"name[\s:]+([A-Z\s]+)", text.upper())
        if name_match:
            details["name"] = name_match.group(1).strip()
        
        # Extract DOB
        dob_match = re.search(r"birth[\s:]+(\d{2}[\/\-]\d{2}[\/\-]\d{4})", text.lower())
        if dob_match:
            details["dob"] = dob_match.group(1)
        
        # Extract expiry
        expiry_match = re.search(r"valid\s+till[\s:]*(\d{2}[\/\-]\d{2}[\/\-]\d{4})", text.lower())
        if expiry_match:
            details["expiry"] = expiry_match.group(1)
        
        return details
