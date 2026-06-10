from django.urls import path
from . import views

urlpatterns = [
    path('q1/', views.q1_sync_demo,      name='q1_sync'),
    path('q2/', views.q2_thread_demo,    name='q2_thread'),
    path('q3/', views.q3_transaction_demo, name='q3_transaction'),
]
