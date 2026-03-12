import boto3
from flask import current_app

def get_sns_client():
    region = current_app.config.get('AWS_REGION', 'us-east-1')
    endpoint_url = current_app.config.get('AWS_ENDPOINT_URL')
    if endpoint_url:
        return boto3.client('sns', region_name=region, endpoint_url=endpoint_url)
    return boto3.client('sns', region_name=region)

def publish_booking_confirmation(email, booking_details):
    # In a real app, this would publish to a specific topic
    # For now, we'll log it or mock an SNS publish if no topic configured
    sns = get_sns_client()
    message = f"Booking Confirmed! Details: {booking_details}"
    print(f"SNS Publish Attempt -> Email: {email}, Message: {message}")
    # topic_arn = current_app.config.get('SNS_CANCELLATION_TOPIC_ARN')
    # if topic_arn:
    #     sns.publish(TopicArn=topic_arn, Message=message, Subject="TravelGo Booking Confirmation")

def publish_cancellation_alert(email, booking_id):
    sns = get_sns_client()
    message = f"Your booking {booking_id} has been cancelled successfully."
    print(f"SNS Publish Attempt -> Email: {email}, Message: {message}")
