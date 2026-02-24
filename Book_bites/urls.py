"""
URL configuration for Book_bites project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app1 import views
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('admin/', admin.site.urls),
    path("",views.home,name="home"),  
    path("userlogin/",views.userlogin,name="login_user"), 
    path("register/",views.register,name="register"),
    path('buy-now/<int:book_id>/', views.buy_now, name='buy_now'), 
    path("add_cart/",views.add_to_cart,name="add_cart"),
    path("add_book/",views.add_book,name="add_book"),
    path('add-to-cart/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('view-cart/', views.view_cart, name='view_cart'),
    path('delete-cart-item/<int:item_id>/', views.delete_cart_item, name='delete_cart_item'),
    path('fake-payment/', views.fake_payment, name='fake_payment'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('checkout/', views.checkout, name='checkout'),
    path("clienthome/",views.clienthome,name="clienthome"),
    path("payment_info/",views.payment_info,name="payment_info"),
    path("profile/",views.profile,name="profile"),
    path("logout/",views.user_logout,name="logout"),
    path("about/",views.about,name="about"),
    path("categories/",views.categories,name="categories"),
    path("user_edit/<int:id>",views.user_edit,name="user_edit"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)