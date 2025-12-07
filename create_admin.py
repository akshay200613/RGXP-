import os
import django
import sys

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from config import API_USERNAME, API_PASSWORD

def create_admin():
    if not User.objects.filter(username=API_USERNAME).exists():
        print(f"Creating user: {API_USERNAME}")
        User.objects.create_superuser(API_USERNAME, 'admin@example.com', API_PASSWORD)
        print("User created successfully.")
    else:
        print(f"User {API_USERNAME} already exists.")

if __name__ == "__main__":
    create_admin()
