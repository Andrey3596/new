import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from '../pages/LoginPage.vue'
import DishesView from '../views/DishesView.vue' 
import CategoriesView from '../views/CategoriesView.vue'
import OrdersView from '../views/OrdersView.vue'
import OrderItemsView from '../views/OrderItemsView.vue'
import ProfilesView from '../views/ProfilesView.vue'
import OtpPage from '../pages/OtpPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    { path: "/", redirect: "/dishes" }, 
    { path: "/login", component: LoginPage },
    { path: "/dishes", component: DishesView },
    { path: "/categories", component: CategoriesView },
    { path: "/orders", component: OrdersView },
    // Добавляем маршруты:
    { path: "/orderitems", component: OrderItemsView },
    { path: "/profiles", component: ProfilesView },
    { path: "/otp", component: OtpPage },
  ],
})

export default router