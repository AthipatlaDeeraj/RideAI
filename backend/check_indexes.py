from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['ride_aggregator']

print('Current indexes on users collection:')
for idx in db.users.list_indexes():
    print(f'  - {idx["name"]}: {idx.get("key", {})}')
