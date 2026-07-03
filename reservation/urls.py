from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('flight/<int:flight_id>/', views.flight_detail, name='flight_detail'),
    path('book/<int:flight_id>/', views.book_flight, name='book_flight'),
    path('bookings/', views.my_bookings, name='my_bookings'),
    path('add-flight/', views.add_flight, name='add_flight'),
    path('manage-flights/', views.manage_flights, name='manage_flights'),
    path('delete-flight/<int:flight_id>/', views.delete_flight, name='delete_flight'),

    # User Auth
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
