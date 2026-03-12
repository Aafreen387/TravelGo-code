import boto3
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

region = os.environ.get('AWS_REGION', 'us-east-1')
endpoint_url = os.environ.get('AWS_ENDPOINT_URL')

dynamodb = boto3.resource('dynamodb', region_name=region, endpoint_url=endpoint_url)

def seed_transport():
    table = dynamodb.Table('TravelGo_Transport')
    # User provided Bus data
    bus_data = [
        {"id": "B1", "name": "Super Luxury Bus", "source": "Hyderabad", "dest": "Bangalore", "price": 800},
        {"id": "B2", "name": "Express Bus", "source": "Chennai", "dest": "Hyderabad", "price": 700}
    ]
    # User provided Train data
    train_data = [
        {"id": "T1", "name": "Rajdhani Express", "source": "Hyderabad", "dest": "Delhi", "price": 1500},
        {"id": "T2", "name": "Shatabdi Express", "source": "Chennai", "dest": "Bangalore", "price": 900}
    ]
    # User provided Flight data
    flight_data = [
        {"id": "F1", "name": "Indigo 6E203", "source": "Hyderabad", "dest": "Dubai", "price": 8500},
        {"id": "F2", "name": "Air India AI102", "source": "Delhi", "dest": "Singapore", "price": 9500}
    ]
    
    # Consolidate and translate into DynamoDB expected schema
    # Adding a default date of 2026-03-12 for all of them so they can be searched easily.
    default_date = "2026-03-12"
    
    items = []
    
    for bus in bus_data:
        items.append({
            'TransportID': bus['id'],
            'Type': 'Bus',
            'Origin_Destination_Date': f"{bus['source']}_{bus['dest']}_{default_date}",
            'Origin': bus['source'],
            'Destination': bus['dest'],
            'Date': default_date,
            'Price': bus['price'],
            'AvailableSeats': 40,
            'Name': bus['name']
        })

    for train in train_data:
        items.append({
            'TransportID': train['id'],
            'Type': 'Train',
            'Origin_Destination_Date': f"{train['source']}_{train['dest']}_{default_date}",
            'Origin': train['source'],
            'Destination': train['dest'],
            'Date': default_date,
            'Price': train['price'],
            'AvailableSeats': 100,
            'Name': train['name']
        })

    for flight in flight_data:
        items.append({
            'TransportID': flight['id'],
            'Type': 'Flight',
            'Origin_Destination_Date': f"{flight['source']}_{flight['dest']}_{default_date}",
            'Origin': flight['source'],
            'Destination': flight['dest'],
            'Date': default_date,
            'Price': flight['price'],
            'AvailableSeats': 150,
            'Name': flight['name']
        })

    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print("Seeded new Transport data.")

def seed_hotels():
    table = dynamodb.Table('TravelGo_Hotels')
    
    # User provided Hotel data
    hotel_data = [
        {"id": "H1", "name": "Grand Palace", "city": "Chennai", "type": "Luxury", "price": 4000},
        {"id": "H2", "name": "Budget Inn", "city": "Hyderabad", "type": "Budget", "price": 1500}
    ]
    
    items = []
    for hotel in hotel_data:
        items.append({
            'HotelID': hotel['id'],
            'Name': hotel['name'],
            'Location': hotel['city'],
            'Category': hotel['type'],
            'PricePerNight': hotel['price'],
            'AvailableRooms': 25
        })
        

    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print("Seeded Hotels data.")

if __name__ == '__main__':
    seed_transport()
    seed_hotels()
    print("Seeding complete.")
