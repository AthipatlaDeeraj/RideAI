from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['ride_aggregator']

try:
    result = db.users.drop_index('email_1')
    print(f'✓ Successfully dropped email_1 index: {result}')
except Exception as e:
    print(f'Error dropping email_1 index: {e}')

print('\nRemaining indexes:')
for idx in db.users.list_indexes():
    print(f'  - {idx["name"]}')
