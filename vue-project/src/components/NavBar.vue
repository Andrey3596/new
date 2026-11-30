<script setup>
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const { isAuthenticated, userName } = storeToRefs(profileStore)

async function onLogoutButtonClick() {
    profileStore.logout();
}
</script>

<template>
    <nav class="navbar navbar-expand-sm bg-body-tertiary mb-4">
        <div class="container-fluid">
            <a class="navbar-brand" href="#">Кафе</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <router-link class="nav-link" to="/dishes">Блюда</router-link>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/categories">Категории</router-link>
                    </li>
                    <!-- Добавляем ссылки: -->
                    <li class="nav-item">
                        <router-link class="nav-link" to="/orders">Заказы</router-link>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/orderitems">Позиции заказов</router-link>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/profiles">Профили</router-link>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/admin">Админка</a>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/otp">Ввести OTP</router-link>
                    </li>
                </ul>
                <div role="search" class="d-flex align-items-center gap-2">
                    <span v-if="userName">Авторизован: {{ userName }}</span>
                    <span v-else>Не авторизован</span>
                    
                    <router-link v-if="!isAuthenticated" to="/login" class="btn btn-outline-primary btn-sm">
                        Войти
                    </router-link>
                    <button v-if="isAuthenticated" class="btn btn-outline-danger btn-sm" @click="onLogoutButtonClick">
                        Выйти
                    </button>
                </div>
            </div>
        </div>
    </nav>
</template>