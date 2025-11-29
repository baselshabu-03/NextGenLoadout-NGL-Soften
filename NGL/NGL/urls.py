"""
URL configuration for NGL project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from NextGen import views 

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home),

    path('index', views.index),

    path('shop', views.shop, name='shop'),
    # path('cart', views.cart),

    path('add-to-cart/<str:product_id>/', views.add_to_cart , name='add_to_cart'),

    path('cart/remove/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('cart/', views.view_cart, name='view_cart'),

    path('cart/increase/<int:item_id>/', views.increase_quantity, name='increase_quantity'),

    path('cart/decrease/<int:item_id>/', views.decrease_quantity, name='decrease_quantity'),

    path('cart/clear', views.clear_cart, name='clear_cart'),

    path('save/<str:product_id>/', views.save_product, name='save_product'),

    path('remove_saved/<str:product_id>/', views.remove_saved_product, name='remove_saved_product'),

    path('about', views.about),

    path('services', views.services),
    # path('blog', views.blog),

    path('contact', views.contact),

    path('checkout', views.checkout, name='checkout'),

    path('thankyou', views.thankyou),

    path('register', views.registration),

    path('signin', views.login),

    path('logout', views.logout, name="logout"),  # Assuming logout redirects to login

    path('dashboard', views.dash),  # Assuming you have a dashboard view, "Name" = "admin" Password = "6174"

    path('orders', views.orders),  # Assuming you have a orders view

    path('admin_orders', views.admin_orders, name="admin_orders"),  # Assuming you have a orders view

    path('products', views.products, name="products"),  # Assuming you have a products view

    path('settings', views.settings),  # Assuming you have a settings view

    path('profile', views.profile, name="profile"),  # Assuming you have a profile view

    path('editprofile', views.edit_profile),  # Assuming you have an edit profile view

    path('addprod', views.addprod),  # Assuming you have a view for adding products

    path('updateprod', views.updateprod),  # Assuming you have a view for updating products

    path('deleteprod', views.deleteprod),  # Assuming you have a view for deleting products

    path('changepass', views.change_password),  # Assuming you have a change password view

    path('pay', views.pay),  # Assuming you have a payment view

    path('payment/<str:username>', views.payment, name="payment"),  # Assuming you have a payment processing view

    path('forgot',views.forgot_password,name="forgot"),

    path('reset/<token>',views.reset_password,name='reset_password'),

    path('cancel_request/<str:id>', views.cancel_request, name='cancel_request'),

    path('cancel_approve/<str:id>', views.cancel_approve, name='cancel_approve')
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)