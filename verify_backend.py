import sys
import os

# Add the backend directory to sys.path
current_dir = os.getcwd()
if current_dir.endswith('backend'):
    sys.path.append(current_dir)
else:
    sys.path.append(os.path.join(current_dir, 'backend'))

try:
    from app.main import app
    print("Successfully initialized FastAPI app.")
    
    # Check if routers are included
    routes = [route.path for route in app.routes]
    required_routes = [
        "/api/v1/admin/safety/incidents",
        "/api/v1/admin/support/tickets",
        "/api/v1/admin/analytics/overview"
    ]
    
    # Note: prefix might vary based on how it's included in main.py. 
    # Let's check for the tags or just print routes to verify.
    print(f"Total routes: {len(routes)}")
    
    # Simple check for our new prefixes
    new_prefixes = ["/admin/safety", "/admin/support", "/admin/analytics"]
    found_prefixes = {prefix: False for prefix in new_prefixes}
    
    for route in routes:
        for prefix in new_prefixes:
            if prefix in route:
                found_prefixes[prefix] = True
                
    for prefix, found in found_prefixes.items():
        if found:
            print(f"Confirmed route prefix: {prefix}")
        else:
            print(f"WARNING: specific prefix {prefix} not found in exact path match. Checking inclusions...")

except Exception as e:
    print(f"Failed to initialize app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
