from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Restaurant, MenuItem, Order, OrderItem


# =========================
# HOME & RESTAURANTS
# =========================

def home(request):
    query = request.GET.get('q', '')
    min_rating = request.GET.get('rating', '')

    restaurants = Restaurant.objects.all()

    if query:
        restaurants = restaurants.filter(
            name__icontains=query
        ) | restaurants.filter(
            location__icontains=query
        )

    if min_rating:
        restaurants = restaurants.filter(rating__gte=min_rating)

    return render(request, 'home.html', {
        'restaurants': restaurants,
        'query': query,
        'min_rating': min_rating
    })



def restaurant_detail(request, id):
    restaurant = get_object_or_404(Restaurant, id=id)
    menu_items = MenuItem.objects.filter(restaurant=restaurant)

    return render(request, 'restaurant_detail.html', {
        'restaurant': restaurant,
        'menu_items': menu_items
    })


# =========================
# CART
# =========================

def add_to_cart(request, item_id):
    cart = request.session.get('cart', {})
    item_id = str(item_id)

    cart[item_id] = cart.get(item_id, 0) + 1
    request.session['cart'] = cart
    request.session.modified = True

    return redirect('view_cart')


@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    subtotal = 0

    for item_id, quantity in cart.items():
        item = MenuItem.objects.get(id=int(item_id))
        item.quantity = quantity
        item.subtotal = item.price * quantity
        subtotal += item.subtotal
        items.append(item)

    tax = int(subtotal * 0.05)
    total = subtotal + tax + 40

    return render(request, 'order_summary.html', {
        'items': items,
        'subtotal': subtotal,
        'tax': tax,
        'total': total
    })


def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    cart.pop(str(item_id), None)
    request.session['cart'] = cart
    return redirect('view_cart')


# =========================
# ORDERS
# =========================

@login_required
def place_order(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('home')

    total = 0
    order = Order.objects.create(
        user=request.user,
        total_amount=0
    )

    for item_id, quantity in cart.items():
        item = MenuItem.objects.get(id=int(item_id))
        subtotal = item.price * quantity
        total += subtotal

        OrderItem.objects.create(
            order=order,
            item=item,
            quantity=quantity,
            price=item.price
        )

    order.total_amount = total
    order.save()

    request.session['cart'] = {}

    return render(request, 'order_success.html', {
        'order': order
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {
        'orders': orders
    })


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_detail.html', {
        'order': order
    })


# =========================
# CHATBOT (STRUCTURED + REAL)
# =========================

def chatbot_api(request):
    query = request.GET.get("message", "").lower()
    items = MenuItem.objects.all()

    if "coffee" in query:
        items = items.filter(name__icontains="coffee")

    elif "paneer" in query or "veg" in query:
        items = items.filter(name__icontains="paneer")

    elif "chicken" in query:
        items = items.filter(name__icontains="chicken")

    elif "burger" in query:
        items = items.filter(name__icontains="burger")

    elif "pizza" in query:
        items = items.filter(name__icontains="pizza")

    elif "dessert" in query or "sweet" in query:
        items = (
            items.filter(name__icontains="cake") |
            items.filter(name__icontains="pastry") |
            items.filter(name__icontains="sheera")
        )

    elif "cheap" in query or "budget" in query:
        items = items.filter(price__lte=200)

    elif "spicy" in query:
        items = (
            items.filter(name__icontains="tikka") |
            items.filter(name__icontains="chilli") |
            items.filter(name__icontains="peri")
        )

    if not items.exists():
        return JsonResponse({
            "type": "text",
            "reply": "🤖 Try: coffee, paneer, chicken, cheap food, spicy food"
        })

    items = items[:6]

    return JsonResponse({
        "type": "recommendations",
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "price": item.price,
                "restaurant": item.restaurant.name
            }
            for item in items
        ]
    })


@require_POST
def chatbot_add_to_cart(request):
    item_id = request.POST.get("item_id")

    if not item_id:
        return JsonResponse({"success": False})

    cart = request.session.get("cart", {})
    item_id = str(item_id)

    cart[item_id] = cart.get(item_id, 0) + 1
    request.session["cart"] = cart
    request.session.modified = True

    item = MenuItem.objects.get(id=int(item_id))

    return JsonResponse({
        "success": True,
        "message": f"{item.name} added to cart 🛒"
    })


# =========================
# AUTH
# =========================

def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        if user:
            login(request, user)
            return redirect('home')

    return render(request, 'login.html')


def signup_view(request):
    if request.method == "POST":
        User.objects.create_user(
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        return redirect('login')

    return render(request, 'signup.html')


def logout_view(request):
    logout(request)
    return redirect('home')
