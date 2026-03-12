import boto3
from boto3.dynamodb.conditions import Key, Attr
from flask import current_app
import uuid

def get_dynamodb_resource():
    region = current_app.config.get('AWS_REGION', 'us-east-1')
    endpoint_url = current_app.config.get('AWS_ENDPOINT_URL')
    if endpoint_url:
        return boto3.resource('dynamodb', region_name=region, endpoint_url=endpoint_url)
    return boto3.resource('dynamodb', region_name=region)

# User abstraction
def get_user_by_email(email):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Users')
    response = table.query(
        IndexName='EmailIndex',
        KeyConditionExpression=Key('Email').eq(email)
    )
    items = response.get('Items', [])
    return items[0] if items else None

def create_user(name, email, password_hash):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Users')
    user_id = str(uuid.uuid4())
    table.put_item(
        Item={
            'UserID': user_id,
            'Name': name,
            'Email': email,
            'PasswordHash': password_hash
        }
    )
    return user_id

# Transport abstraction
def search_transport(transport_type, origin, destination, date):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Transport')
    gsi_range_key = f"{origin}_{destination}_{date}"
    response = table.query(
        IndexName='SearchIndex',
        KeyConditionExpression=Key('Type').eq(transport_type) & Key('Origin_Destination_Date').eq(gsi_range_key)
    )
    return response.get('Items', [])

def get_transport(transport_id):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Transport')
    response = table.get_item(Key={'TransportID': transport_id})
    return response.get('Item')

# Hotel abstraction
def search_hotels(location, category=None):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Hotels')
    key_exp = Key('Location').eq(location)
    if category:
        key_exp = key_exp & Key('Category').eq(category)
        
    response = table.query(
        IndexName='LocationCategoryIndex',
        KeyConditionExpression=key_exp
    )
    return response.get('Items', [])

def get_hotel(hotel_id):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Hotels')
    response = table.get_item(Key={'HotelID': hotel_id})
    return response.get('Item')

# Booking abstraction
def create_booking(user_id, entity_id, entity_type, amount):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Bookings')
    booking_id = str(uuid.uuid4())
    table.put_item(
        Item={
            'BookingID': booking_id,
            'UserID': user_id,
            'EntityID': entity_id,
            'Type': entity_type,
            'Status': 'Confirmed',
            'TotalAmount': amount
        }
    )
    return booking_id

def get_user_bookings(user_id):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Bookings')
    response = table.query(
        IndexName='UserBookingsIndex',
        KeyConditionExpression=Key('UserID').eq(user_id)
    )
    return response.get('Items', [])

def cancel_booking(booking_id):
    dynamodb = get_dynamodb_resource()
    table = dynamodb.Table('TravelGo_Bookings')
    response = table.update_item(
        Key={'BookingID': booking_id},
        UpdateExpression="SET Status = :s",
        ExpressionAttributeValues={':s': 'Cancelled'},
        ReturnValues="ALL_NEW"
    )
    return response.get('Attributes')
