import urllib.request
import urllib.parse
import urllib.error
import json
import sys

BASE_URL = "http://localhost:8000/api/v1"

def make_request(url, method="GET", data=None, headers=None):
    if headers is None:
        headers = {}
    
    if data:
        data = json.dumps(data).encode('utf-8')
        headers['Content-Type'] = 'application/json'
        
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req) as response:
            if response.status >= 400:
                print(f"Request failed: {response.status} {response.reason}")
                return None
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} {e.reason}")
        print(e.read().decode('utf-8'))
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}")
        sys.exit(1)

def login(role, phone, password):
    url = f"{BASE_URL}/auth/login"
    data = {"phone": phone, "password": password, "role": role}
    response = make_request(url, "POST", data)
    return response["access_token"]

def run_test():
    print("1. Logging in as Customer...")
    cust_token = login("customer", "+1234567890", "password123")
    print("   Customer logged in.")

    print("\n2. Reporting Safety Incident...")
    report_data = {
        "type": "unsafe_driving",
        "description": "Driver was texting while driving",
        "location": "Test Location, NY",
        "severity": "high"
    }
    url = f"{BASE_URL}/safety/report"
    headers = {"Authorization": f"Bearer {cust_token}"}
    response = make_request(url, "POST", report_data, headers)
    
    incident_id = response.get("id")
    print(f"   Incident reported with ID: {incident_id}")

    print("\n3. Logging in as Admin...")
    admin_token = login("admin", "+919999999999", "Admin@123")
    print("   Admin logged in.")

    print("\n4. Fetching Incidents as Admin...")
    url = f"{BASE_URL}/admin/safety/incidents"
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = make_request(url, "GET", None, headers)
    
    incidents = response.get("incidents", [])
    found = False
    for inc in incidents:
        if inc["id"] == incident_id:
            found = True
            print("   Found the reported incident in Admin list.")
            break
    
    if not found:
        print("   FAILED: Incident not found in admin list.")
        sys.exit(1)

    print("\n5. Resolving Incident with Reply...")
    reply_data = {
        "status": "resolved",
        "reply": "Driver has been suspended pending investigation."
    }
    url = f"{BASE_URL}/admin/safety/incidents/{incident_id}/status"
    headers = {"Authorization": f"Bearer {admin_token}"}
    make_request(url, "PUT", reply_data, headers)
    print("   Incident resolved.")

    print("\n6. Verifying Customer View...")
    url = f"{BASE_URL}/safety/my-reports"
    headers = {"Authorization": f"Bearer {cust_token}"}
    response = make_request(url, "GET", None, headers)
    
    my_reports = response
    found_resolved = False
    for rep in my_reports:
        if rep["id"] == incident_id:
            if rep["status"] == "resolved" and rep["admin_reply"] == reply_data["reply"]:
                print("   SUCCESS: Customer sees resolved status and admin reply.")
                found_resolved = True
            else:
                print(f"   FAILED: Status or reply mismatch. Status: {rep['status']}, Reply: {rep.get('admin_reply')}")
            break
            
    if not found_resolved:
        sys.exit(1)

    print("\n✅ End-to-End Safety Verification Passed!")

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)
