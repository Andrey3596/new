from django.core.management.base import BaseCommand
from faker import Faker
import random
from django.contrib.auth.models import User
from orders.models import Profile, Category, Dish, Order, OrderItem, DishImage

class Command(BaseCommand):
    help = 'Генерирует тестовые данные (не менее 1000 записей)'

    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        
        self.stdout.write("Начинаем генерацию данных...")

        # 1. Создаем пользователей и профили
        for _ in range(20):
            username = fake.unique.user_name()
            User.objects.create_user(username=username, password='password123')
            
        users = User.objects.all()
        profiles = Profile.objects.all()

        # 2. Генерируем категории (50 штук)
        categories = []
        for _ in range(50):
            cat = Category.objects.create(
                name=fake.word().capitalize()
            )
            categories.append(cat)

        # 3. Генерируем Блюда (1000 штук)
        dishes = []
        for _ in range(1000):
            dish = Dish.objects.create(
                name=fake.word().capitalize() + " " + fake.word(),
                description=fake.text(max_nb_chars=100),
                price=fake.random_number(digits=3),
                category=random.choice(categories),
                user=random.choice(users)
            )
            dishes.append(dish)

        self.stdout.write(self.style.SUCCESS('Создано 1000 блюд!'))

        # 4. Генерируем Заказы (500 штук)
        orders = []
        for _ in range(500):
            order = Order.objects.create(
                user=random.choice(profiles),
                status=random.choice(['processing', 'ready', 'completed', 'cancelled']),
                total_amount=0
            )
            orders.append(order)

        # 5. Генерируем Позиции заказов (1500 штук)
        for _ in range(1500):
            dish = random.choice(dishes)
            order = random.choice(orders)
            quantity = random.randint(1, 5)
            OrderItem.objects.create(
                order=order,
                dish=dish,
                quantity=quantity,
                price=dish.price
            )

        # 6. Генерируем Фотографии для блюд (по 3 штуки на каждое блюдо)
        self.stdout.write("Генерируем фото для блюд...")
        for dish in dishes:
            for _ in range(3):
                DishImage.objects.create(
                    dish=dish,
                    picture=f"dish_images/fake_{fake.uuid4()}.jpg" # Создаем фейковый путь
                )

        self.stdout.write(self.style.SUCCESS('Генерация успешно завершена!'))
        self.stdout.write(self.style.SUCCESS(f'Всего блюд: {Dish.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Всего заказов: {Order.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Всего позиций: {OrderItem.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Всего фото: {DishImage.objects.count()}'))