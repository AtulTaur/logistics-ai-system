"""
Test Script for Logistics AI System API
Demonstrates all API endpoints
"""
import requests
import json
import time
from pathlib import Path


API_BASE = "http://localhost:8000"


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*50)
    print("TEST 1: Health Check")
    print("="*50)
    
    response = requests.get(f"{API_BASE}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    print("✅ Health check passed")


def test_upload_document(file_path):
    """Test document upload"""
    print("\n" + "="*50)
    print("TEST 2: Upload Document")
    print("="*50)
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        print("Creating sample document...")
        create_sample_document(file_path)
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{API_BASE}/upload", files=files)
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    assert response.status_code == 200
    print("✅ Upload successful")
    
    return data['document_id']


def test_ask_question(doc_id, question):
    """Test question answering"""
    print("\n" + "="*50)
    print(f"TEST 3: Ask Question - '{question}'")
    print("="*50)
    
    payload = {
        "document_id": doc_id,
        "question": question,
        "confidence_threshold": 0.5
    }
    
    response = requests.post(
        f"{API_BASE}/ask",
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload)
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    print(f"\nAnswer: {data['answer']}")
    print(f"Confidence: {data['confidence']:.2%}")
    
    if data['sources']:
        print(f"\nSources ({len(data['sources'])}):")
        for i, source in enumerate(data['sources'], 1):
            print(f"  {i}. Similarity: {source['similarity']:.2%}")
            print(f"     Text: {source['text'][:100]}...")
    
    assert response.status_code == 200
    print("✅ Question answered")
    
    return data


def test_extract_data(doc_id):
    """Test structured extraction"""
    print("\n" + "="*50)
    print("TEST 4: Extract Structured Data")
    print("="*50)
    
    payload = {"document_id": doc_id}
    
    response = requests.post(
        f"{API_BASE}/extract",
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload)
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    print("\nExtracted Fields:")
    for key, value in data.items():
        status = "✓" if value else "✗"
        print(f"  {status} {key}: {value or 'Not found'}")
    
    assert response.status_code == 200
    print("\n✅ Extraction completed")
    
    return data


def test_list_documents():
    """Test document listing"""
    print("\n" + "="*50)
    print("TEST 5: List Documents")
    print("="*50)
    
    response = requests.get(f"{API_BASE}/documents")
    data = response.json()
    
    print(f"Total documents: {data['count']}")
    for doc in data['documents']:
        print(f"  - {doc['filename']} (ID: {doc['id'][:8]}..., Chunks: {doc['chunks']})")
    
    assert response.status_code == 200
    print("✅ Documents listed")


def create_sample_document(file_path):
    """Create a sample logistics document for testing"""
    sample_content = """
RATE CONFIRMATION
Date: January 15, 2024

SHIPMENT DETAILS
Shipment ID: SHIP-2024-001
Reference: BOL-456789

SHIPPER INFORMATION
Company: Acme Manufacturing Inc.
Address: 123 Industrial Pkwy, Detroit, MI 48201
Contact: John Smith
Phone: (313) 555-0100

CONSIGNEE INFORMATION
Company: Beta Distribution Center
Address: 456 Warehouse Blvd, Chicago, IL 60601
Contact: Jane Doe
Phone: (312) 555-0200

PICKUP DETAILS
Date: January 15, 2024
Time: 08:00 AM EST
Location: Detroit, MI

DELIVERY DETAILS
Date: January 17, 2024
Time: 05:00 PM CST
Location: Chicago, IL

EQUIPMENT
Type: 53' Dry Van
Mode: Truck / LTL

FREIGHT DETAILS
Weight: 45,000 lbs
Commodity: Electronics Components
Class: 85
Pallet Count: 20

CARRIER INFORMATION
Company: Premium Freight Lines
SCAC: PRFL
MC Number: 123456

RATE INFORMATION
Base Rate: $2,450.00
Fuel Surcharge: $245.00
Total Rate: $2,695.00
Currency: USD
Payment Terms: Net 30

SPECIAL INSTRUCTIONS
- Handle with care
- Inside delivery required
- Liftgate service needed at delivery
- Temperature controlled not required

TERMS AND CONDITIONS
This rate is valid for 30 days from the date of issue.
All shipments subject to carrier's standard terms and conditions.

CONFIRMED BY
Name: Sarah Johnson
Title: Logistics Manager
Date: January 15, 2024
"""
    
    with open(file_path, 'w') as f:
        f.write(sample_content)
    
    print(f"✅ Created sample document: {file_path}")


def run_all_tests():
    """Run complete test suite"""
    print("\n" + "="*70)
    print("🚚 LOGISTICS AI SYSTEM - API TEST SUITE")
    print("="*70)
    
    try:
        # Test 1: Health check
        test_health_check()
        time.sleep(1)
        
        # Test 2: Upload document
        sample_file = "sample_rate_confirmation.txt"
        doc_id = test_upload_document(sample_file)
        time.sleep(1)
        
        # Test 3: Ask questions
        questions = [
            "What is the carrier rate?",
            "Who is the shipper?",
            "When is the pickup scheduled?",
            "What type of equipment is required?",
            "Who is the carrier?",
        ]
        
        for question in questions:
            test_ask_question(doc_id, question)
            time.sleep(1)
        
        # Test 4: Extract structured data
        test_extract_data(doc_id)
        time.sleep(1)
        
        # Test 5: List documents
        test_list_documents()
        
        print("\n" + "="*70)
        print("✅ ALL TESTS PASSED!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n⚠️  Make sure the server is running on http://localhost:8000")
    print("Run: python main.py")
    input("\nPress Enter when server is ready...")
    
    run_all_tests()
