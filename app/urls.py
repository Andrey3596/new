from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter


from orders.api import (
    CategorysViewSet, DishsViewSet, OrdersViewSet, 
    OrderItemsViewSet, ProfileViewSet, DishImagesViewSet
)
from orders import views

router = DefaultRouter()
router.register("orders", OrdersViewSet, basename="orders")
router.register('dishes', DishsViewSet, basename='dish')
router.register('orderitems', OrderItemsViewSet, basename='orderitem')
router.register('categories', CategorysViewSet, basename='category')
router.register('dishimages', DishImagesViewSet, basename='dishimage')
router.register('profile', ProfileViewSet, basename='profile')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    # Оставляем наши старые пути, если они нужны для HTML, или убираем
    path('', views.ShowOrdersView.as_view()), 
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)