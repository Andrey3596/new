from rest_framework import mixins, viewsets
from rest_framework.viewsets import ModelViewSet
from orders.models import Dish, Category, Order, OrderItem, Profile, DishImage
from orders.serializers import OrderSerializer, CategorySerializer, DishSerializer, OrderItemSerializer, ProfileSerializer, DishImageSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth.models import User
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db.models import Avg, Count, Max, Min
from rest_framework import serializers
import pyotp
import datetime
from orders.permissions import TotpRequired, IsStaffOrAdmin
from openpyxl import Workbook
from django.http import HttpResponse


class OrdersViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet
    ):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    class statsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_amount = serializers.FloatField()
        max_amount = serializers.FloatField()
        min_amount = serializers.FloatField()

    @action(detail=False, methods=['GET'], url_path="stats", pagination_class=None)
    def get_stats(self, request, *args, **kwargs):
        stats = Order.objects.aggregate(
            count=Count('*'),
            avg_amount=Avg('total_amount'),
            max_amount=Max('total_amount'),
            min_amount=Min('total_amount'),
        )
        serializer = self.statsSerializer(instance=stats)
        return Response(serializer.data)

    def get_queryset(self):
        qs = super().get_queryset()
        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)
        user_param = self.request.query_params.get('user_id')
        if user_param:
            qs = qs.filter(user_id=user_param)
        amount_param = self.request.query_params.get('total_amount')
        if amount_param:
            qs = qs.filter(total_amount__lte=amount_param)
        return qs
    
    
class CategorysViewSet(mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    class statsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        min_id = serializers.IntegerField()
        max_id = serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path="stats", pagination_class=None)
    def get_stats(self, request, *args, **kwargs):
        stats = Category.objects.aggregate(
            count=Count('*'),
            min_id=Min('id'),
            max_id=Max('id'),
        )
        serializer = self.statsSerializer(instance=stats)
        return Response(serializer.data)

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), TotpRequired(), IsStaffOrAdmin()]

    def get_queryset(self):
        qs = super().get_queryset()
        name_param = self.request.query_params.get('name')
        if name_param:
            qs = qs.filter(name__icontains=name_param)
        return qs

class DishsViewSet(mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet):
    
    queryset = Dish.objects.all()
    serializer_class = DishSerializer
    permission_classes = [IsAuthenticated] 

    def get_queryset(self):
        qs = super().get_queryset()
        
        name_param = self.request.query_params.get('name')
        if name_param:
            qs = qs.filter(name__icontains=name_param)

        price_param = self.request.query_params.get('price')
        if price_param:
            qs = qs.filter(price__lte=price_param) 

        category_param = self.request.query_params.get('category_id')
        if category_param:
            qs = qs.filter(category_id=category_param)

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)
            return qs 
            
        return qs.filter(user=self.request.user)

    class statsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_price = serializers.FloatField()
        max_price = serializers.FloatField()
        min_price = serializers.FloatField()

    @action(detail=False, methods=['GET'], url_path="stats", pagination_class=None)
    def get_stats(self, request, *args, **kwargs):
        stats = Dish.objects.aggregate(
            count=Count('*'),
            avg_price=Avg('price'),
            max_price=Max('price'),
            min_price=Min('price'),
        )
        serializer = self.statsSerializer(instance=stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['GET'], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        wb = Workbook()
        ws = wb.active
        ws.title = "Блюда"

        ws.append(["ID", "Название", "Описание", "Цена", "Категория", "Автор"])

        for dish in queryset:
            ws.append([
                dish.id,
                dish.name,
                dish.description,
                float(dish.price) if dish.price else 0,
                dish.category.name if dish.category else "—",
                dish.user.username if dish.user else "—"
            ])

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="dishes_export.xlsx"'
        wb.save(response)
        
        return response

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), TotpRequired(), IsStaffOrAdmin()]
    
    
class DishImagesViewSet(
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet
):
    queryset = DishImage.objects.all()
    serializer_class = DishImageSerializer
    permission_classes = [IsAuthenticated]
    
class OrderItemsViewSet(mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]

    class statsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_quantity = serializers.FloatField()
        max_quantity = serializers.IntegerField()
        min_quantity = serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path="stats", pagination_class=None)
    def get_stats(self, request, *args, **kwargs):
        stats = OrderItem.objects.aggregate(
            count=Count('*'),
            avg_quantity=Avg('quantity'),
            max_quantity=Max('quantity'),
            min_quantity=Min('quantity'),
        )
        serializer = self.statsSerializer(instance=stats)
        return Response(serializer.data)

    def get_queryset(self):
        qs = super().get_queryset()
        
        order_param = self.request.query_params.get('order')
        if order_param:
            qs = qs.filter(order_id=order_param)
            
        dish_param = self.request.query_params.get('dish_id')
        if dish_param:
            qs = qs.filter(dish_id=dish_param)
            
        quantity_param = self.request.query_params.get('quantity')
        if quantity_param:
            qs = qs.filter(quantity__lte=quantity_param)
            
        price_param = self.request.query_params.get('price')
        if price_param:
            qs = qs.filter(price__lte=price_param)
            
        return qs


class ProfileViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

    def get_permissions(self):
        if self.action in ['login', 'get_me']:
            return []
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        
        username_param = self.request.query_params.get('username')
        if username_param:
            qs = qs.filter(user__username__icontains=username_param)
            
        role_param = self.request.query_params.get('role')
        if role_param:
            qs = qs.filter(role=role_param)
            
        return qs

    @method_decorator(ensure_csrf_cookie)
    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "is_superuser": self.request.user.is_superuser,
                "role": self.request.user.profile.role if hasattr(self.request.user, 'profile') else 0,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data.get('username')
        password = self.request.data.get('password')

        success = False
        status_code = 403
        
        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({'success': success}, status=status_code)

    class OTPSerializer(serializers.Serializer):
        key = serializers.CharField()

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.TOTP(self.request.user.profile.totp_key)
        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Система отмечания")
        return Response({"url": url})

    @action(detail=False, url_path="validate-totp", methods=['POST'])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k = pyotp.TOTP(self.request.user.profile.totp_key)
        if k.verify(serializer.validated_data['key']):
            request.session['totp_activated'] = True
            request.session['totp_timeout'] = (datetime.datetime.now() + datetime.timedelta(seconds=360)).timestamp()
            return Response({'status': 'ok'})
            
        request.session['totp_activated'] = False
        return Response({'status': 'restricted'})

    @action(detail=False, url_path='otp-status')
    def get_otp_status(self, *args, **kwargs):
        totp_activated = self.request.session.get('totp_activated', False)
        totp_timeout = self.request.session.get('totp_timeout')
        
        if totp_activated and totp_timeout and totp_timeout < datetime.datetime.now().timestamp():
            totp_activated = False
            
        return Response({'otp_good': totp_activated})