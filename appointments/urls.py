from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('book/<str:pk>/', views.book, name='book'),
    path('appointments/', views.appointments, name='appointments'),
    path('appointments/<str:pk>/<str:action>/', views.change_status, name='change_status'),
    path('manage/', views.manage, name='manage'),
    path('manage/<str:pk>/edit/', views.edit_slot, name='edit_slot'),
    path('manage/<str:pk>/delete/', views.delete_slot, name='delete_slot'),
]
