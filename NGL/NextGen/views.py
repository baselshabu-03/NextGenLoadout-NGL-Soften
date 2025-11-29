from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
import razorpay
from django.contrib import messages
from django.utils.crypto import get_random_string
from  django.core.mail import send_mail
from .models import *
import uuid

# Create your views here.

def index(request):
    return render(request, template_name="index.html")

def about(request):
    return render(request, template_name="about.html")

def services(request):
    return render(request, template_name="services.html")

# def blog(request):
#     return render(request, template_name="blog.html")

def contact(request):
    if request.method == "POST":
        a = request.POST['c1']
        b = request.POST['c2']
        c = request.POST['c3']
        d = request.POST.get('c4', '')

        print("DEBUG:", a, b, c, d)  # See if message is coming correctly

        data = ContactUs(first_name=a, last_name=b, email=c, message=d)
        data.save()

        return HttpResponse("We have received your message. Thank you for contacting us!  Our admin will connect with you soon.<br> <a href='/contact'>Go Back</a>")
    return render(request, template_name="contact.html")

def shop(request):
    query = request.GET.get('search', '') # fetch search term from GET

    if query:
        # Search both by product_id and name (case-insensitive)
        data = ProductList.objects.filter(product_id__icontains=query) | ProductList.objects.filter(name__icontains=query)
    else:
        data = ProductList.objects.all() # fetch all products if no search term

    # Apply filters
    data = apply_filter(request, data)

    return render(request, template_name="shop.html", context={'products': data})

def apply_filter(request, data):
    category_filter = request.GET.get('category', '')  # fetch category filter
    brand_filter = request.GET.get('brand', '')        # fetch brand filter

    # Apply category filter if provided
    if category_filter:
        data = data.filter(category__icontains=category_filter.strip())

    # Apply brand filter if provided
    if brand_filter:
        data = data.filter(brand__icontains=brand_filter.strip())

    return data

def save_product(request, product_id):
    if 'user_id' not in request.session:
        return redirect('signin')  # Redirect if not logged in

    user = get_object_or_404(CreateAccount, id=request.session['user_id'])
    product = get_object_or_404(ProductList, product_id=product_id)

    # Save the product for this user (avoid duplicates)
    SavedProducts.objects.get_or_create(user=user, product=product)

    # Redirect back to shop or saved products page
    return redirect('shop')  # or 'saved_products'

def remove_saved_product(request, product_id):
    if 'user_id' not in request.session:
        return redirect('signin')  # Redirect if not logged in

    user = get_object_or_404(CreateAccount, id=request.session['user_id'])
    product = get_object_or_404(ProductList, product_id=product_id)

    # Delete only the saved item for this user
    SavedProducts.objects.filter(user=user, product=product).delete()

    # Redirect back to profile page
    return redirect('profile')

# def cart(request):
#     return render(request, template_name="cart.html")

def checkout(request):
    # Assign user early
    if 'user_id' in request.session:
        user = get_object_or_404(CreateAccount, id=request.session['user_id'])
    else:
        user = None  # or handle not logged-in users

    if request.method == "POST": 
        a = request.POST.get('a1') 
        b = request.POST.get('a2') 
        c = request.POST.get('a3') 
        d = request.POST.get('a4') 
        e = request.POST.get('a5') 
        f = request.POST.get('a6') 
        h = request.POST.get('a8')  # mobile

        # Save address
        data = Address( user=user, fullname=a, address=b, city=c, state=d, country=e, zip_code=f, mobile=h) 
        data.save() 

        return redirect('checkout')

    # ✅ Cart items
    if 'user_id' in request.session:
        user = get_object_or_404(CreateAccount, id=request.session['user_id'])
        cart_items = Cart.objects.filter(username=user)
    else:
        cart_items = Cart.objects.none()

    # ✅ Grand total
    grand_total = sum(item.product.price * item.quantity for item in cart_items)
    request.session['grand_total'] = float(grand_total)

    # Fetch only this user's addresses
    if 'user_id' in request.session:
        user = get_object_or_404(CreateAccount, id=request.session['user_id'])
        addresses = Address.objects.filter(user=user)
    else:
        addresses = Address.objects.none()

    return render(request, "checkout.html", context={
        'addresses': addresses,
        'display_items': cart_items,
        'grand_total': grand_total,
        'user':user.username
    })

def thankyou(request):
    #Check if user is authenticated
    if 'user_id' not in request.session:
        return redirect('signin') # Redirect to login if not authenticated
    
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])

    # Clear the user's cart after successful checkout
    Cart.objects.filter(username=user).delete()

    # Render thank you page
    return render(request, template_name="thankyou.html")

def dash(request):
    return render(request, template_name="dash.html")

def orders(request):
    user_id = request.session.get('user_id')
    admin_id = request.session.get('admin_id')

    # If neither user nor admin is logged in, redirect to signin
    if not user_id and not admin_id:
        return redirect('signin')

    # If it's a user
    if user_id:
        user = get_object_or_404(CreateAccount, id=user_id)
        data = OrderList.objects.filter(customer=user).order_by('-order_date')
        return render(request, "orders.html", {'c': data})

    # If it's an admin
    if admin_id:
        # Optional: adjust to show all orders or admin-specific logic
        data = OrderList.objects.all().order_by('-order_date')
        return render(request, "orders.html", {'c': data})

def admin_orders(request):
    data = OrderList.objects.all().order_by('-order_date')
    return render(request, "orders.html", {'c': data})

def products(request):
    query = request.GET.get('search', '') # fetch search term from GET
    if query:
        # Search both by product_id and name (case-insensitive)
        data = ProductList.objects.filter(product_id__icontains=query) | ProductList.objects.filter(name__icontains=query)
    else:
        data = ProductList.objects.all()
    return render(request, template_name="products.html", context={'b': data})

def settings(request):
    return render(request, template_name="settings.html")

def profile(request):
    if 'user_id' in request.session:
        user_id = request.session['user_id']
        # Fetch the logged-in user's data using their ID
        data = get_object_or_404(CreateAccount, id=user_id)

        # Fetch the UserProfile linked to this user (by username or any other identifier)
        profile_data = UserProfile.objects.filter(email=data).first()

        saved = SavedProducts.objects.filter(user=data)

        orders = OrderList.objects.filter(customer=data).order_by('-order_date')

        return render(request, template_name="profile.html", context={"d": data, "profile": profile_data, 'saved_products': saved, "orders": orders })

    elif 'admin_id' in request.session:
        return render(request, template_name="dash.html")

    else:
        return render(request, template_name="index.html")


def edit_profile(request):
    if 'user_id' not in request.session:
        return redirect('login')  # Redirect if not authenticated

    user_id = request.session['user_id']
    user = get_object_or_404(CreateAccount, id=user_id)

    # Get or create UserProfile linked to this user
    profile, created = UserProfile.objects.get_or_create(email=user)

    if request.method == "POST":
        fname = request.POST.get('fname')
        dob = request.POST.get('dob')
        gender = request.POST.get('f3')
        mob = request.POST.get('mob')
        proimg = request.FILES.get('proimg')

        print("DEBUG: Received form data:", fname, dob, gender, mob, proimg)

        # Update the existing profile instead of creating a new one
        profile.full_name = fname
        profile.dob = dob
        profile.gender = gender
        profile.mobile = mob
        if proimg:
            profile.profile_photo = proimg
        profile.save()

        return redirect('profile')

    # GET request: show existing profile data in the form
    context = {
        "d": user,
        "profile": profile
    }
    return render(request, template_name="editprofile.html", context=context)

def registration(request):
    if request.method == "POST":
        a = request.POST['n1']
        b = request.POST['n2']
        c = request.POST['n3']

        if CreateAccount.objects.filter(username=a).exists():
            return HttpResponse("Username already exists. Please choose a different username.")

        data = CreateAccount(username=a, password=b, email=c)
        data.save()

        data2 = SignIn(username=a, password=b)
        data2.save()

        return HttpResponse("Account created successfully! Sign in to continue.")
    return render(request, template_name="login.html")

def home(request):
    if 'user_id' in request.session:
        print("user")
        return render(request, template_name="index.html")
    elif 'admin_id' in request.session:
        print("admin")
        return render(request, template_name="dash.html")
    else:
        return render(request, template_name="login.html")

def login(request):
    if request.method == "POST":
        a = request.POST['n1'] #username
        b = request.POST['n2'] #password
        print(a, b)

        if a == "admin" and b == "6174":
            request.session['admin_id'] = a
            return redirect(home)
        
        else:
            try:
                data = SignIn.objects.get(username=a)
                if data.password == b:
                    # Fetch user details for profile
                    create_account_user = get_object_or_404(CreateAccount, username=a)

                    # Store user info in session
                    request.session['user_id'] = create_account_user.id

                    return redirect(home)
                else:
                    return HttpResponse("Invalid Password")
            except Exception as e:
                return HttpResponse(e)

        # if signin.objects.filter(username=a, password=b).exists():
        #     return redirect(home)
        # else:
        #     return HttpResponse("Invalid credentials. Please try again.")
    return render(request, template_name="login.html")

def logout(request):
    if 'user_id' in request.session:
        request.session.flush()
        return redirect(home)

    elif 'admin_id' in request.session:
        request.session.flush()
        return redirect(home)

def change_password(request):
    if request.method == "POST":
        x = request.POST['p1']
        y = request.POST['p2']
        z = request.POST['p3']

        if y !=z:
            return HttpResponse("Passwords do not match.")
        
        data = SignIn.objects.filter(password=x)
        data.update(password=y)

        data2 = CreateAccount.objects.filter(password=x)
        data2.update(password=y)

        return HttpResponse("Password changed successfully! Please login again.")
    return render(request, template_name="changepass.html")

def addprod(request):
    if request.method == "POST":
        a = request.POST['f1']
        b = request.POST['f2']
        c = request.POST['f3']
        d = request.POST['f4']
        e = request.FILES['f5']
        f = request.POST['f6']
        g = request.POST['f7']  # Default to 'General' if not provided
        h = request.POST['f8']   # Default to 'Generic' if not provided

        if ProductList.objects.filter(product_id=a).exists():
            return HttpResponse("Product ID already exists. Please choose a different Product ID.")

        data = ProductList.objects.create(product_id=a, name=b, stock=c, price=d, image=e, action=f, category=g, brand=h)
        data.save()

        return redirect('products')
    return render(request, template_name="addprod.html")

def updateprod(request):
    product = None

    # Step 1: If product ID is submitted, fetch product
    if request.method == "POST" and 'search' in request.POST:
        product_id = request.POST.get('f1', '').strip()
        try:
            product = ProductList.objects.get(product_id=product_id)
        except ProductList.DoesNotExist:
            return HttpResponse("Product not found. Please check the Product ID.")
        
    # Step 2: If product is found, render update form
    elif request.method == "POST" and 'update' in request.POST:
        product_id = request.POST['f1']
        try:
            product = ProductList.objects.get(product_id=product_id)
        except ProductList.DoesNotExist:
            return HttpResponse("Product not found. Please check the Product ID.")
        
        # Update product details
        product.name = request.POST.get('f2', product.name)
        product.stock = request.POST.get('f3', product.stock)
        product.price = request.POST.get('f4', product.price)
        product.action = request.POST.get('f6', product.action)
        product.category = request.POST.get('f7', product.category)
        product.brand = request.POST.get('f8', product.brand)

        #Update image if a new file is uploaded
        if 'f5' in request.FILES:
            product.image = request.FILES['f5']

        product.save()
        return redirect('products')

    return render(request, template_name="updateprod.html", context={'product': product})

def deleteprod(request):
    if request.method == "POST":
        p_id = request.POST.get('f1', '').strip()
        try:
            product = ProductList.objects.get(product_id=p_id)
            product.delete()
            return redirect('products')
        except ProductList.DoesNotExist:
            return HttpResponse("Product not found. Please check the Product ID.")
    return render(request, template_name="deleteprod.html")

def add_to_cart(request, product_id):
    # Check if user is authenticated
    if 'user_id' not in request.session:
        return redirect('signin') # Redirect to login if not authenticated
    
    # Fetch the logged-in user from CreateAccount model
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])

    # Get the product
    product = get_object_or_404(ProductList, product_id=product_id)

    # Use user instead of request.user
    cart_item, created = Cart.objects.get_or_create(username=user, product=product)

    if not created:
        cart_item.quantity += 1
    cart_item.save()

    return redirect('view_cart')

def view_cart(request):
    # Check if user is authenticated
    if 'user_id' not in request.session:
        return redirect('signin') # Redirect to login if not authenticated
    
    # Get logged-in user from CreateAccount model
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])

    # Filter cart items by this user
    cart_items = Cart.objects.filter(username=user)
    total = sum(item.total_price for item in cart_items)

    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

def remove_from_cart(request, cart_id):
    if 'user_id' not in request.session:
        return redirect('signin')  # Redirect to login if not authenticated

    user = get_object_or_404(CreateAccount, id=request.session['user_id'])

    # Fetch the cart item belonging to the current user
    cart_item = get_object_or_404(Cart, id=cart_id, username=user)

    # Delete the item
    cart_item.delete()
    return redirect('view_cart')

def increase_quantity(request, item_id):
    if 'user_id' not in request.session:
        return redirect('signin')  # Redirect to login if not authenticated
    
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])
    cart_item = get_object_or_404(Cart, id=item_id, username=user)

    cart_item.quantity += 1
    cart_item.save()
    print(cart_item.quantity)

    return redirect('view_cart')

def decrease_quantity(request, item_id):
    if 'user_id' not in request.session:
        print("DEBUG: user not logged in")
        return redirect('signin')
    
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])
    print(f"DEBUG: user = {user}")

    try:
        cart_item = get_object_or_404(Cart, id=item_id, username=user)
        print(f"DEBUG: Found cart item: {cart_item.product.name}, qty={cart_item.quantity}")
    except Exception as e:
        print(f"DEBUG: Could not find cart item. Error: {e}")
        return redirect('view_cart')

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
        print(f"DEBUG: Decreased quantity to {cart_item.quantity}")
    else:
        cart_item.delete()
        print("DEBUG: Item deleted (quantity was 1)")

    return redirect('view_cart')

def clear_cart(request):
    if 'user_id' not in request.session:
        return redirect('signin') # Redirect if not authenticated
    
    user = get_object_or_404(CreateAccount, id=request.session['user_id'])

    if request.method == "POST": # Only clear cart on POST request (Safety)
        Cart.objects.filter(username=user).delete()
        return redirect('view_cart')
    
    return redirect('view_cart') #Fallback if accessed via GET

def pay(request):
    #user-paying payment
    amount = None
    if request.method == "POST":
        amount = int(request.POST['n1'])*100
        order_currency = 'INR'
        client = razorpay.Client(
            auth=("rzp_test_SROSnyInFv81S4", "WIWYANkTTLg7iGbFgEbwj4BM"))
    # cursor = connection.cursor()
    # cursor.execute(
    #     "update inspection_details set status='completed', fine_paid_date = curdate() where insp_id='" + str(
    #         id) + "' ")
    # payment = client.order.create({'amount': amount, 'currency': 'INR', 'payment_capture': '1'})
    return render(request, "pay.html",{'r':amount})

def payment(request, username):
    grand_total = request.session.get('grand_total', 0)

    user = CreateAccount.objects.get(username=username)

    cart_items = Cart.objects.filter(username=user)
    address = Address.objects.filter(user=user).first()  # ✅ safe lookup

    for item in cart_items:
        item.product.stock -= item.quantity
        item.product.save()

        OrderList.objects.create(
            id=str(uuid.uuid4()),  # Generate a unique order ID
            customer=user,
            product=item.product,
            quantity=item.quantity,
            address=address,
            mode_of_payment="Razorpay",
            amount=grand_total,
            status="Processing"
        )

    return render(request, "payment.html", {'grand': grand_total})

#forgot password
def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('r1')
        try:
            u = CreateAccount.objects.get(email=email)
        except:
            messages.info(request,"Email id not registered")
            return redirect(forgot_password)
        # Generate and save a unique token
        token = get_random_string(length=4)
        PasswordReset.objects.create(username=u, token=token)

        # Send email with reset link
        reset_link = f'http://127.0.0.1:8000/reset/{token}'
        try:
            send_mail('Reset Your Password', f'Click the link to reset your password: {reset_link}','settings.EMAIL_HOST_USER', [email],fail_silently=False)
            # return render(request, 'emailsent.html')
        except:
            messages.info(request,"Network connection failed")
            return redirect(forgot_password)

    return render(request, 'resetemail.html')

#reset password
def reset_password(request, token):
    # Verify token and reset the password
    password_reset = PasswordReset.objects.get(token=token)
    # usr = user.objects.get(id=password_reset.user_id)
    if request.method == 'POST':
        new_password = request.POST.get('np')
        repeat_password = request.POST.get('cp')
        if repeat_password == new_password:
            u = password_reset.username.username
            data = SignIn.objects.filter(username=u)
            data.update(password=new_password)

            data2 = CreateAccount.objects.filter(username=u)
            data2.update(password=new_password)

            # password_reset.user.password=new_password
            # password_reset.user.save()
            # # password_reset.delete()
            return redirect(login)
    return render(request, 'resetpass.html',{'token':token})

def cancel_request(request, id):
    order = OrderList.objects.get(id=id)
    if order.status == "Processing":
        order.status = "Cancellation Requested"
        order.save()
    return redirect('profile')

def cancel_approve(request, id):
    order = OrderList.objects.get(id=id)
    order.status = "Cancelled"
    order.product.stock += order.quantity
    order.product.save()
    order.save()
    return redirect('admin_orders')