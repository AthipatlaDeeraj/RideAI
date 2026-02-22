"""
Utility script to clean up old test rides from the database

Usage:
    python cleanup_rides.py            # Remove rides older than 1 hour
    python cleanup_rides.py --all      # Remove ALL rides (careful!)
"""

import requests
import sys

BASE_URL = "http://localhost:9000"

def cleanup_old_rides():
    """Delete rides older than 1 hour"""
    print("🗑️  Cleaning up old rides (older than 1 hour)...")
    response = requests.delete(f"{BASE_URL}/api/v1/admin/cleanup-old-rides")
    if response.ok:
        data = response.json()
        print(f"✅ {data['message']}")
    else:
        print(f"❌ Failed to cleanup: {response.text}")

def cleanup_all_rides():
    """Delete ALL rides"""
    confirm = input("⚠️  WARNING: This will delete ALL rides. Are you sure? (yes/no): ")
    if confirm.lower() != 'yes':
        print("❌ Cleanup cancelled")
        return
    
    print("🗑️  Cleaning up ALL rides...")
    response = requests.delete(f"{BASE_URL}/api/v1/admin/cleanup-all-rides")
    if response.ok:
        data = response.json()
        print(f"✅ {data['message']}")
    else:
        print(f"❌ Failed to cleanup: {response.text}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        cleanup_all_rides()
    else:
        cleanup_old_rides()
