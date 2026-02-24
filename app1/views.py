from django.shortcuts import render,redirect,get_object_or_404
from app1.models import clientuser,Book,Cart,CartItem
from django.http import JsonResponse
from .models import Payment, Cart, CartItem,Order
from django.contrib.auth.models import User
import uuid


# Create your views here.
def home(request):
    f_book=Book.objects.all()[:4]
    all_book=Book.objects.all()[:]
    bu_book=Book.objects.all()[3:6]
    t_book=Book.objects.all()[5:8]
    r_book=Book.objects.all()[2:4]
    A_book=Book.objects.all()[4:6]
    F_book=Book.objects.all()[6:8]
    
    if 'user_id' in request.session:
        user_id=request.session['user_id']
        user=clientuser.objects.get(id=user_id) 
        return render(request,"index.html",{'user':user,'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})
    return  render(request,"index.html",{'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})

def userlogin(request):
    if 'user_id' in request.session:
        user_id=request.session['user_id']
        return redirect(home)
    if request.method == "POST":
        username=request.POST.get("email")
        password=request.POST.get("password")
        print(username,password)
        user=clientuser.objects.filter(email=username,password=password).first()
        if user:
            request.session['user_id']=user.id
            return redirect(home)
    return render(request,"login.html")
def register(request):
    if request.method == "POST":
        name=request.POST.get("username")
        phone=request.POST.get("phone")
        email=request.POST.get("email")
        password1=request.POST.get("password1")
        password2=request.POST.get("password2")
        # print(name,email,phone,password1,password2)
        if clientuser.objects.filter(email=email).exists():
            error="email is alredy register"
            return render(request,"register.html",{'error':error})
        if password1 != password2:
            error="password is not match"
            return render(request,"register.html",{'error1':error})
        user=clientuser.objects.create(name=name,email=email,phone=phone,password=password1)
        user.save()
        return redirect(userlogin)
    return render(request,"register.html")

def user_logout(request):
    request.session.flush()
    return redirect(userlogin)

def buy_book(request):
    if 'user_id' in request.session:
        user_id=request.session["user_id"]
        user=clientuser.objects.get(id=user_id)
        return render(request,"index.html",{'user':user})
    else:
        return redirect(userlogin)
    
def add_to_cart(request, book_id):
    if 'user_id' in request.session:
        user_id=request.session["user_id"]
        book = Book.objects.get(id=book_id)

    # Get the current user from the session
        user = clientuser.objects.get(id=user_id)

    # Check if the user already has a cart
        cart, created = Cart.objects.get_or_create(user=user)

    # Check if the book is already in the cart
        cart_item, created = CartItem.objects.get_or_create(cart=cart, book=book)

        if not created:
        # If the item is already in the cart, increase the quantity
            cart_item.quantity += 1
            cart_item.save()
        else:
        # If it's a new item, set quantity to 1
            cart_item.quantity = 1
            cart_item.save()
    else:
        return redirect(userlogin)    
    return redirect('view_cart')

def view_cart(request):
    if 'user_id' in request.session:
        user = clientuser.objects.get(id=request.session['user_id'])
        cart = Cart.objects.filter(user=user).first()

        if cart:
            cart_items = cart.items.all()
            total_price = sum(item.total_price() for item in cart_items)
            return render(request, 'add_to_cart.html', {'user':user,'cart_items': cart_items, 'total_price': total_price})
        else:
            cart_items = []
            total_price = 0
            return render(request, 'add_to_cart.html', {'user':user,'cart_items': cart_items, 'total_price': total_price})
    return render(request, 'add_to_cart.html')
import json
def update_cart_item(request, item_id):
    if request.method == "POST":
        data = json.loads(request.body)
        quantity = data['quantity']
        
        cart_item = CartItem.objects.get(id=item_id)
        cart_item.quantity = quantity
        cart_item.save()

        # Recalculate the total price
        total_price = sum(item.total_price() for item in cart_item.cart.items.all())

        return JsonResponse({'total_price': total_price})
def add_book(request):
    if request.method == "POST":
        name=request.POST.get("name")    
        authar=request.POST.get("authar")    
        price=request.POST.get("price")    
        p_img=request.FILES.get("p_img")
        print(p_img)
        if Book.objects.filter(title=name).exists():
            error="book is already exist"
            return render(request,"add_book.html",{"error1":error})
        add=Book.objects.create(title=name,authar=authar,p_img=p_img,price=price)
        add.save()
        return redirect(add_book)
    return render(request, "add_book.html")

def delete_cart(request):
    data=Book.objects.all()
    data.delete()
    return redirect(home)

def delete_cart_item(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(CartItem, id=item_id)
        item.delete()
    
    return redirect('view_cart')

def fake_payment(request):
    user = clientuser.objects.get(id=request.session['user_id'])
    cart = Cart.objects.filter(user=user).first()
    
    if not cart:
        return redirect('view_cart')

    total_price = sum(item.total_price() for item in cart.items.all())

    if request.method == "POST":
        payment_method = request.POST.get('payment_method')
        transaction_id = str(uuid.uuid4())  # Generate Unique Transaction ID

        # Save order details
        order = Order.objects.create(
            user=user,
            total_price=total_price,
            payment_method=payment_method,
            transaction_id=transaction_id,
            status="Completed" if payment_method == "online" else "Pending"
        )

        # Clear the cart after purchase
        cart.items.all().delete()
        cart.delete()

        return redirect('order_confirmation', order_id=order.id)

    return render(request, "fake_payment.html", {"user": user, "total_price": total_price})

def order_confirmation(request, order_id):
    try:
        order = Order.objects.get(id=order_id)  # Order को DB से लाएं
    except Order.DoesNotExist:
        return render(request, 'order_not_found.html')  # अगर Order ना मिले तो Error Page दिखाएं

    return render(request, 'order_confirmation.html', {'order': order})


def buy_now(request, book_id):
    book = get_object_or_404(Book, id=book_id)  # जिस बुक को खरीदा जा रहा है
    
    # User की जानकारी लें (Session में User ID होनी चाहिए)
    user = get_object_or_404(clientuser, id=request.session['user_id'])  

    # Fake Transaction ID Generate करें
    transaction_id = str(uuid.uuid4()).replace("-", "").upper()[:12]  

    # Order Confirmation Page पर भेजें
    return render(request, 'order_confirmation.html', {
        'user': user,
        'book': book,
        'transaction_id': transaction_id
    })
    
    


def checkout(request):
    if request.method == "POST":
        user = clientuser.objects.get(id=request.session['user_id'])
        cart = Cart.objects.filter(user=user).first()

        if not cart or not cart.items.exists():
            return redirect('view_cart')

        total_price = sum(item.total_price() for item in cart.items.all())
        payment_method = request.POST.get('payment_method')

        # **Set Status Based on Payment Method**
        if payment_method == "online":
            status = "Paid"
        else:
            status = "Pending"  # For COD, it remains pending

        order = Order.objects.create(
            user=user,
            total_price=total_price,
            payment_method=payment_method,
            status=status  # **Assign status here**
        )

        # **Clear cart after order is placed**
        cart.items.all().delete()

        return redirect('order_confirmation', order_id=order.id)

    return render(request, 'checkout.html')


# client_admin
def clienthome(request):
    if 'user_id' not in  request.session:
        return redirect(userlogin) 
    data=request.session.get('user_id')
    user=clientuser.objects.get(id=data)
    print(user)
    return render(request,"clientpenal/index.html",{'user':user})

def payment_info(request):
    if "user_id" in request.session:
        data=request.session.get('user_id')
        user=clientuser.objects.get(id=data)
        # amount=Payment.objects.all()
        amount = Payment.objects.filter(user=user)
    # print(amount)
    return render(request,"clientpenal/payment-info.html",{'user':user,'amount_detail':amount})


def profile(request):
    data=request.session.get('user_id')
    user=clientuser.objects.get(id=data)
    return render(request,"clientpenal/profile.html",{'user':user})


def view_suggestion(request):
    data=request.session.get('user_id')
    user=clientuser.objects.get(id=data)
    data=User.objects.all()
    return render(request,"clientpenal/view_suggestion.html",{'user':user,'data':data})


def user_edit(request,id):
    data=clientuser.objects.get(pk=id)
    if request.method == "POST":
        data.name=request.POST.get("name")
        data.phone=request.POST.get("number")
        data.email=request.POST.get("email")
        data.password=request.POST.get("password")
        data.save()
        return redirect(profile)
    return render(request,"clientpenal/profile1.html",{'data':data})


def about(request):
    f_book=Book.objects.all()[::-4]
    all_book=Book.objects.all()[:]
    bu_book=Book.objects.all()[3:6]
    t_book=Book.objects.all()[5:8]
    r_book=Book.objects.all()[2:4]
    A_book=Book.objects.all()[4:6]
    F_book=Book.objects.all()[6:8]
    if 'user_id' in request.session:
        user_id=request.session['user_id']
        user=clientuser.objects.get(id=user_id)
        return render(request,"about.html",{"user":user,'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})
    return render(request,"about.html",{'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})
def categories(request):
    f_book=Book.objects.all()[4:7]
    all_book=Book.objects.all()[:]
    bu_book=Book.objects.all()[3:6]
    t_book=Book.objects.all()[5:8]
    r_book=Book.objects.all()[2:4]
    A_book=Book.objects.all()[4:6]
    F_book=Book.objects.all()[6:8]
    if 'user_id' in request.session:
        user_id=request.session['user_id']
        user=clientuser.objects.get(id=user_id)
        return render(request,"categories.html",{"user":user,'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})
    return render(request,"categories.html",{'F_book':f_book,'all_book':all_book,'bu_book':bu_book,'A_book':A_book,'t_book':t_book,'r_book':r_book,'fu_book':F_book})