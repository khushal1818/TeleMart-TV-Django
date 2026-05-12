from itertools import product
from django.shortcuts import get_object_or_404, render,redirect
from django.views import View
from .models import Customer, Product, Cart, OrderPlaced
from.forms import CustomerRegistrationForm,CustomerProfileForm
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator




class ProductView(View):
    def get(self, request):
        # Filter products by category
        lcd = Product.objects.filter(category='L')
        led = Product.objects.filter(category='Led')
        oled = Product.objects.filter(category='O')

        # Calculate the cart count for the authenticated user
        if request.user.is_authenticated:
            cart_count = Cart.objects.filter(user=request.user).count()
        else:
            cart_count = 0

        # Render the template and pass the data to the context
        return render(request, 'app/home.html', {
            'lcd': lcd,
            'led': led,
            'oled': oled,
            'cart_count': cart_count,  # Include the cart count in the context
        })


class ProductDetailView(View):
 def get(self, request, pk):
  product = Product.objects.get(pk=pk)
  item_already_in_cart = False
  if request.user.is_authenticated:
    item_already_in_cart = Cart.objects.filter(Q(product=product.id) & Q(user=request.user)).exists()
#   print(item_already_in_cart)
  return render(request, 'app/productdetail.html',
                {'product': product, 'item_already_in_cart': item_already_in_cart}
)


def home(request):
 return render(request, 'app/home.html')

def product_detail(request):
 return render(request, 'app/productdetail.html')

@login_required
def add_to_cart(request):
 user=request.user
 product_id = request.GET.get('prod_id')
 product = Product.objects.get(id=product_id)
 Cart(user=user, product=product).save()
#  print(Cart)
 return redirect('/cart')

@login_required
def show_cart(request):
 if request.user.is_authenticated:
  user=request.user
  cart = Cart.objects.filter(user=user)
  cart_count = sum(item.quantity for item in cart)

  # print(cart)
  amount = 0.0
  shipping_amount = 0.0
  total_amount = 0.0
  cart_product = [p for p in Cart.objects.all() if p.user == user]
  # print(cart_product)

  if cart_product:
   for p in cart_product:
    tempamount = (p.quantity * p.product.discounted_price)
    amount += tempamount
    
   return render(request, 'app/addtocart.html', {'carts':cart, 'amount':amount, 'cart_count':cart_count})

  else:
   return render(request, 'app/emptycart.html')
   


def plus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        if not prod_id:
            return JsonResponse({'error': 'Product ID is missing'}, status=400)
        try:
            c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
            if c.quantity < c.product.stock:  # Check if current quantity is less than stock
                c.quantity += 1
                c.save()

                # Calculate total amount
                amount = 0.0
                shipping = 0.0
                cart_product = Cart.objects.filter(user=request.user)
                for p in cart_product:
                    tempamount = (p.quantity * p.product.discounted_price)
                    amount += tempamount

                data = {
                    'quantity': c.quantity,
                    'amount': amount
                }
                return JsonResponse(data)
            else:
                return JsonResponse({'error': 'Cannot exceed stock quantity', 'quantity': c.quantity}, status=400)
        except Cart.DoesNotExist:
            return JsonResponse({'error': 'Cart item does not exist'}, status=404)

        
def minus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        if not prod_id:
            return JsonResponse({'error': 'Product ID is missing'}, status=400)
        try:
            c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
            c.quantity -= 1
            c.save()
            amount = 0.0
            shipping = 0.0
            cart_product = Cart.objects.filter(user=request.user)
            for p in cart_product:
                tempamount = (p.quantity * p.product.discounted_price)
                amount += tempamount
            data = {
                'quantity': c.quantity,
                'amount': amount
            }
            return JsonResponse(data)
        except Cart.DoesNotExist:
            return JsonResponse({'error': 'Cart item does not exist'}, status=404)


def remove_cart(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        if not prod_id:
            return JsonResponse({'error': 'Product ID is missing'}, status=400)
        try:
            c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
            c.quantity -= 1
            c.delete()
            amount = 0.0
            shipping = 0.0
            cart_product = Cart.objects.filter(user=request.user)
            for p in cart_product:
                tempamount = (p.quantity * p.product.discounted_price)
                amount += tempamount
            data = {
                'amount': amount
            }
            return JsonResponse(data)
        except Cart.DoesNotExist:
            return JsonResponse({'error': 'Cart item does not exist'}, status=404)
  

def buy_now(request):
 return render(request, 'app/buynow.html')

def profile(request):
 return render(request, 'app/profile.html')

@login_required
def address(request):
    add = Customer.objects.filter(user=request.user)
    return render(request, 'app/address.html', {'add':add, 'active':'btn-primary'})

def orders(request):
  op = OrderPlaced.objects.filter(user=request.user)
  return render(request, 'app/orders.html', {'order_placed':op})


def oled(request, data=None):
 if data == None:
  oled = Product.objects.filter(category='Oled')
  
 return render(request, 'app/oled.html', {'oled':oled})


# def customerregistration(request):
#  return render(request, 'app/customerregistration.html')

class CustomerRegistrationView(View):
 def get(self, request):
  form = CustomerRegistrationForm
  return render(request, 'app/customerregistration.html',
                {'form':form})
 def post(self, request):
  form = CustomerRegistrationForm(request.POST)
  if form.is_valid():
   form.save()
   messages.success(request, 'Congratulations Registration Successfully')
  return render(request, 'app/customerregistration.html',
                {'form':form})


@login_required
def checkout(request):
 user = request.user
 add = Customer.objects.filter(user=user)
 cart_items = Cart.objects.filter(user=user)
 amount = 0.0
 shipping_amount = 0.0
 cart_product = Cart.objects.filter(user=request.user)
 if cart_product:
    for p in cart_product:
       tempamount = (p.quantity * p.product.discounted_price)
       amount += tempamount
 return render(request, 'app/checkout.html', {'add':add, 'amount':amount, 'cart_items':cart_items})


@login_required
def payment_done(request):
    user = request.user
    custid = request.GET.get('custid')
    customer = Customer.objects.get(id=custid)
    cart = Cart.objects.filter(user=user)
    payment_method = request.GET.get('payment_method') 

    for c in cart:
        product = c.product
        quantity_bought = c.quantity

        # Reduce stock of the product if available
        if product.stock >= quantity_bought:
            product.stock -= quantity_bought
            product.save()
            
            # Save the order
            OrderPlaced(user=user, customer=customer, product=product,
                        quantity=quantity_bought, payment_method=payment_method).save()
        else:
            # If not enough stock, show error (you can redirect with a message or return a specific response)
            return render(f"Insufficient stock for the product: {product.title}", status=400)
        
        # Delete the cart item after order is placed
        c.delete()

    # Redirect to orders page after payment is done and cart is cleared
    return redirect("orders")



@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(OrderPlaced, id=order_id, user=request.user)

    product = order.product

    # + quantity in stock
    product.stock += order.quantity
    product.save()

    order.status = 'Cancelled'
    order.save()

    return redirect('orders')

    
@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        return render(request, 'app/profile.html', {'form': form})
    
    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            usr = request.user
            name = form.cleaned_data['name']
            city = form.cleaned_data['city']
            state = form.cleaned_data['state']
            zipcode = form.cleaned_data['zipcode']
            reg = Customer(user=usr, name=name, city=city, state=state, zipcode=zipcode)
            reg.save()
            messages.success(request, 'Congratulations, Profile Updated!')
        else:
            # Check for errors in the zipcode field and add a custom alert
            if form.errors.get('zipcode'):
                messages.error(request, 'Zipcode is invalid. It should be exactly 6 digits long and contain only numbers.')
        
        return render(request, 'app/profile.html', {'form': form})




def about_us(request):
    return render(request, 'app/about_us.html')

def contact_us(request):
    return render(request, 'app/contact_us.html')