from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import models
import json
import os

# Models
class Bus(models.Model):
    bus_number = models.CharField(max_length=20)
    total_seats = models.IntegerField()
    available_seats = models.IntegerField()
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()

class Booking(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    passenger_name = models.CharField(max_length=100)
    seat_number = models.IntegerField()
    booking_date = models.DateTimeField(auto_now_add=True)

# Views
@csrf_exempt
def list_buses(request):
    if request.method == 'GET':
        buses = Bus.objects.all()
        data = [{
            'id': bus.id,
            'bus_number': bus.bus_number,
            'available_seats': bus.available_seats,
            'source': bus.source,
            'destination': bus.destination,
            'departure_time': bus.departure_time.isoformat()
        } for bus in buses]
        return JsonResponse({'buses': data})

@csrf_exempt
def book_ticket(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        bus = Bus.objects.get(id=data['bus_id'])
        
        if bus.available_seats > 0:
            booking = Booking.objects.create(
                bus=bus,
                passenger_name=data['passenger_name'],
                seat_number=bus.total_seats - bus.available_seats + 1
            )
            bus.available_seats -= 1
            bus.save()
            
            return JsonResponse({
                'status': 'success',
                'booking_id': booking.id,
                'seat_number': booking.seat_number
            })
        return JsonResponse({'status': 'error', 'message': 'No seats available'})

# URLs
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/buses/', list_buses),
    path('api/book/', book_ticket),
]

# Settings
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'your-secret-key')
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'bus_booking'),
        'USER': os.environ.get('DB_USER', 'django_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'django_password'),
        'HOST': os.environ.get('DB_HOST', 'db'),
        'PORT': '3306',
    }
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]