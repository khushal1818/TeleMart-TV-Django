from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static 
from django.contrib.auth import views as auth_views
from .forms import LoginForm

urlpatterns = [
    # path('', views.home),

    path('about_us/', views.about_us, name='about_us'),
    path('contact_us/', views.contact_us, name='contact_us'),
    path('', views.ProductView.as_view(), name="home"),    
    path('product-detail/<int:pk>', views.ProductDetailView.as_view(), name='product-detail'),
    path('add-to-cart/', views.add_to_cart, name='add-to-cart'),
    path('cart/',views.show_cart, name='showcart'),
    path('pluscart/',views.plus_cart),
    path('minuscart/',views.minus_cart),
    path('removecart/',views.remove_cart),
    path('buy/', views.buy_now, name='buy-now'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('address/', views.address, name='address'),
    path('orders/', views.orders, name='orders'),
    path('mobile/', views.oled, name='oled'),
    path('accounts/login/', auth_views.LoginView.as_view
         (template_name='app/login.html', authentication_form=LoginForm),name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name="logout"),
    path('checkout/', views.checkout, name='checkout'),
    path('paymentdone/', views.payment_done, name='paymentdone'),
    path('cancel_order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('registration',views.CustomerRegistrationView.as_view(), 
         name="customerregistration")
    
 ] + static (settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
