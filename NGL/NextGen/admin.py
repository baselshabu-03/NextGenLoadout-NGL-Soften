from django.contrib import admin
from .models import *


# Register your models here.

admin.site.register(CreateAccount)
admin.site.register(SignIn)
admin.site.register(ProductList)
admin.site.register(OrderList)
admin.site.register(PasswordReset)
admin.site.register(ContactUs)
admin.site.register(Address)
admin.site.register(Cart)
admin.site.register(UserProfile)
admin.site.register(SavedProducts)