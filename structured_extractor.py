"""
Structured Data Extractor
Extract predefined shipment fields from documents
"""
import json
import os
import re
from typing import Dict, Optional
import ollama


class StructuredExtractor:
    """Extract structured shipment data from logistics documents"""
    
    def __init__(self):
        """Initialize extractor with Ollama"""
        self.model = os.getenv("OLLAMA_MODEL", "llama3.1")
        
        print("Structured Extractor initialized with Ollama")
    
    def extract_shipment_data(self, text: str, document_id: str) -> Dict[str, Optional[str]]:
        """
        Extract structured shipment data from document text
        
        Fields:
        - shipment_id: Shipment/reference number
        - shipper: Shipper name/address
        - consignee: Consignee name/address
        - pickup_datetime: Pickup date and time
        - delivery_datetime: Delivery date and time
        - equipment_type: Type of equipment (van, flatbed, etc.)
        - mode: Transportation mode (truck, rail, etc.)
        - rate: Shipping rate/cost
        - currency: Currency for rate
        - weight: Shipment weight
        - carrier_name: Carrier/transportation company name
        
        Args:
            text: Full document text
            document_id: Document identifier
            
        Returns:
            Dictionary with extracted fields (null if not found)
        """
        # First try regex-based extraction for common patterns
        regex_extracted = self._regex_extraction(text)
        
        # Then use Ollama for intelligent extraction
        ollama_extracted = self._ollama_extraction(text)
        
        # Merge results (prefer Ollama, fallback to regex)
        merged = {**regex_extracted, **ollama_extracted}
        
        # Ensure all fields are present
        schema = {
            "shipment_id": None,
            "shipper": None,
            "consignee": None,
            "pickup_datetime": None,
            "delivery_datetime": None,
            "equipment_type": None,
            "mode": None,
            "rate": None,
            "currency": None,
            "weight": None,
            "carrier_name": None
        }
        
        for key in schema:
            if key in merged and merged[key]:
                schema[key] = merged[key]
        
        return schema
    
    def _regex_extraction(self, text: str) -> Dict[str, Optional[str]]:
        """Extract using regex patterns (fast but less accurate)"""
        extracted = {}
        
        # Patterns for common fields
        patterns = {
            "shipment_id": [
                r"(?:shipment|reference|order|load)[\s#:]+([A-Z0-9-]+)",
                r"(?:ref|id)[\s#:]+([A-Z0-9-]+)"
            ],
            "rate": [
                r"\$\s?([\d,]+\.?\d*)",
                r"rate[\s:]+\$?\s?([\d,]+\.?\d*)"
            ],
            "weight": [
                r"([\d,]+)\s*(?:lbs?|pounds?|kg|kgs)",
                r"weight[\s:]+(\d+)"
            ],
            "carrier_name": [
                r"carrier[\s:]+([A-Za-z\s&]+?)(?:\n|$|,)",
            ],
            "equipment_type": [
                r"(?:equipment|trailer)[\s:]+(\w+)",
                r"\b(van|flatbed|reefer|tanker|container)\b"
            ]
        }
        
        for field, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    extracted[field] = match.group(1).strip()
                    break
        
        return extracted
    
    def _ollama_extraction(self, text: str) -> Dict[str, Optional[str]]:
        """Extract using Ollama (more accurate than regex)"""
        # Limit text length to avoid token limits
        text_sample = text[:4000] if len(text) > 4000 else text
        
        prompt = f"""Extract structured shipment data from this logistics document.

DOCUMENT TEXT:
{text_sample}

Extract the following fields. Return ONLY a JSON object with these exact keys.
For any field not found in the document, use null.

Required fields:
- shipment_id: Shipment/reference/order/load number
- shipper: Name and/or address of shipper
- consignee: Name and/or address of consignee
- pickup_datetime: Pickup date and time (if available)
- delivery_datetime: Delivery date and time (if available)
- equipment_type: Type of equipment (van, flatbed, reefer, container, etc.)
- mode: Transportation mode (truck, rail, ocean, air, etc.)
- rate: Total shipping rate/cost (numeric value only)
- currency: Currency code (USD, CAD, EUR, etc.)
- weight: Shipment weight with unit (e.g., "45000 lbs")
- carrier_name: Carrier or transportation company name

IMPORTANT:
- Return ONLY the JSON object, no other text
- Use null for missing values
- Be accurate - only extract what's clearly stated
- For dates, preserve the original format if possible

JSON:"""

        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "temperature": 0.1,
                    "top_p": 0.9,
                }
            )
            
            response_text = response['response'].strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                extracted = json.loads(json_str)
                
                # Clean up extracted values
                for key, value in extracted.items():
                    if value is not None:
                        extracted[key] = str(value).strip()

                        if extracted[key].lower() == "null":
                            extracted[key] = None

                return extracted

        except Exception as e:
            print(f"Error in Ollama extraction: {e}")
        
        return {}
    
    def validate_extraction(self, extracted: Dict) -> Dict[str, bool]:
        """
        Validate extracted data
        
        Returns dict of field -> is_valid
        """
        validations = {}
        
        # Shipment ID should be alphanumeric
        if extracted.get("shipment_id"):
            validations["shipment_id"] = bool(re.match(r'^[A-Z0-9-]+$', extracted["shipment_id"], re.IGNORECASE))
        
        # Rate should be numeric
        if extracted.get("rate"):
            try:
                float(re.sub(r'[,$]', '', str(extracted["rate"])))
                validations["rate"] = True
            except:
                validations["rate"] = False
        
        # Currency should be 3 letters
        if extracted.get("currency"):
            validations["currency"] = len(extracted["currency"]) == 3 and extracted["currency"].isalpha()
        
        return validations
