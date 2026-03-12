import boto3
import os
from dotenv import load_dotenv
import time

load_dotenv()

# Configure boto3 client
region = os.environ.get('AWS_REGION', 'us-east-1')
endpoint_url = os.environ.get('AWS_ENDPOINT_URL')

if endpoint_url:
    print(f"Using endpoint URL: {endpoint_url}")
    dynamodb = boto3.resource('dynamodb', region_name=region, endpoint_url=endpoint_url)
    client = boto3.client('dynamodb', region_name=region, endpoint_url=endpoint_url)
else:
    print(f"Using standard AWS DynamoDB in region: {region}")
    dynamodb = boto3.resource('dynamodb', region_name=region)
    client = boto3.client('dynamodb', region_name=region)

def create_table_if_not_exists(table_name, key_schema, attribute_definitions, global_secondary_indexes=None):
    try:
        # Check if table exists
        client.describe_table(TableName=table_name)
        print(f"Table {table_name} already exists. Skipping creation.")
    except client.exceptions.ResourceNotFoundException:
        print(f"Creating table {table_name}...")
        
        table_params = {
            'TableName': table_name,
            'KeySchema': key_schema,
            'AttributeDefinitions': attribute_definitions,
            'BillingMode': 'PAY_PER_REQUEST'
        }
        
        if global_secondary_indexes:
            table_params['GlobalSecondaryIndexes'] = global_secondary_indexes
            
        table = dynamodb.create_table(**table_params)
        table.wait_until_exists()
        print(f"Table {table_name} created successfully.")
    except Exception as e:
        print(f"Error checking/creating table {table_name}: {e}")

def setup_tables():
    # 1. Users Table
    create_table_if_not_exists(
        table_name='TravelGo_Users',
        key_schema=[
            {'AttributeName': 'UserID', 'KeyType': 'HASH'}  # Partition key
        ],
        attribute_definitions=[
            {'AttributeName': 'UserID', 'AttributeType': 'S'},
            {'AttributeName': 'Email', 'AttributeType': 'S'}
        ],
        global_secondary_indexes=[
            {
                'IndexName': 'EmailIndex',
                'KeySchema': [{'AttributeName': 'Email', 'KeyType': 'HASH'}],
                'Projection': {'ProjectionType': 'ALL'}
            }
        ]
    )

    # 2. Transport Table (Flights, Buses, Trains)
    create_table_if_not_exists(
        table_name='TravelGo_Transport',
        key_schema=[
            {'AttributeName': 'TransportID', 'KeyType': 'HASH'}
        ],
        attribute_definitions=[
            {'AttributeName': 'TransportID', 'AttributeType': 'S'},
            {'AttributeName': 'Type', 'AttributeType': 'S'}, # Flight, Bus, Train
            {'AttributeName': 'Origin_Destination_Date', 'AttributeType': 'S'} # GSI Partition Key: e.g. "NY_LA_2023-10-25"
        ],
        global_secondary_indexes=[
            {
                'IndexName': 'SearchIndex',
                'KeySchema': [
                    {'AttributeName': 'Type', 'KeyType': 'HASH'},
                    {'AttributeName': 'Origin_Destination_Date', 'KeyType': 'RANGE'}
                ],
                'Projection': {'ProjectionType': 'ALL'}
            }
        ]
    )

    # 3. Hotels Table
    create_table_if_not_exists(
        table_name='TravelGo_Hotels',
        key_schema=[
            {'AttributeName': 'HotelID', 'KeyType': 'HASH'}
        ],
        attribute_definitions=[
            {'AttributeName': 'HotelID', 'AttributeType': 'S'},
            {'AttributeName': 'Location', 'AttributeType': 'S'},
            {'AttributeName': 'Category', 'AttributeType': 'S'}
        ],
         global_secondary_indexes=[
            {
                'IndexName': 'LocationCategoryIndex',
                'KeySchema': [
                    {'AttributeName': 'Location', 'KeyType': 'HASH'},
                    {'AttributeName': 'Category', 'KeyType': 'RANGE'}
                ],
                'Projection': {'ProjectionType': 'ALL'}
            }
        ]
    )

    # 4. Bookings Table
    create_table_if_not_exists(
        table_name='TravelGo_Bookings',
        key_schema=[
            {'AttributeName': 'BookingID', 'KeyType': 'HASH'}
        ],
        attribute_definitions=[
            {'AttributeName': 'BookingID', 'AttributeType': 'S'},
            {'AttributeName': 'UserID', 'AttributeType': 'S'}
        ],
         global_secondary_indexes=[
            {
                'IndexName': 'UserBookingsIndex',
                'KeySchema': [
                    {'AttributeName': 'UserID', 'KeyType': 'HASH'}
                ],
                'Projection': {'ProjectionType': 'ALL'}
            }
        ]
    )
    print("DynamoDB setup complete.")

if __name__ == "__main__":
    setup_tables()
