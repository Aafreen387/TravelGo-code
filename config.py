import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-secret-key-for-dev')
    SESSION_TYPE = 'filesystem'
    AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
    AWS_ENDPOINT_URL = os.environ.get('AWS_ENDPOINT_URL')
