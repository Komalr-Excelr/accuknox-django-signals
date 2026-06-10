from django.urls import path, include

urlpatterns = [
    path('signals/', include('signals_demo.urls')),
]
