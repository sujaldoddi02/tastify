from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('restaurant/<int:id>/', views.restaurant_detail, name='restaurant_detail'),
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('place-order/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('chatbot/', views.chatbot_api, name='chatbot_api'),
    path('logout/', views.logout_view, name='logout'),   # 👈 THIS WAS MISSING
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('chatbot/add-to-cart/', views.chatbot_add_to_cart, name='chatbot_add_to_cart'),
]
