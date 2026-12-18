from django.urls import path, register_converter

class ObjectIdConverter:
    regex = r"[0-9a-fA-F]{24}"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return str(value)

register_converter(ObjectIdConverter, "oid")

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('doctors/<oid:pk>/', views.doctor_detail, name='doctor_detail'),
    path('manage/doctors/<oid:pk>/edit/', views.edit_doctor, name='edit_doctor'),
    path('book/<oid:pk>/', views.book, name='book'),
    path('appointments/', views.appointments, name='appointments'),
    path('appointments/<oid:pk>/<str:action>/', views.change_status, name='change_status'),
    path('manage/', views.manage, name='manage'),
    path('manage/<oid:pk>/edit/', views.edit_slot, name='edit_slot'),
    path('manage/<oid:pk>/delete/', views.delete_slot, name='delete_slot'),
]
