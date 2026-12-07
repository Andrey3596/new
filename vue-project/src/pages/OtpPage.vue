<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue';
import { useRouter } from 'vue-router';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const router = useRouter();

const totp_url = ref("");
const key = ref("");
const status = ref("");

async function ongeneratetclick() {
  try {
    let r = await axios.post('/api/profile/refresh-totp/');
    totp_url.value = r.data.url;
  } catch (e) {
    alert("Ошибка генерации QR: " + (e.response?.data?.detail || e.message));
  }
}

async function checkkey() {
  try {
    let r = await axios.post('/api/profile/validate-totp/', { key: key.value });
    status.value = r.data.status;
    if (status.value === 'ok') {
      alert("Успешно! Доступ открыт на 60 секунд.");
      await profileStore.checkOtpStatus();
      router.push('/dishes');
    } else {
      alert("Неверный код");
    }
  } catch (e) {
    alert("Ошибка проверки кода");
  }
}
</script>

<template>
  <div class="container mt-4" style="max-width: 400px;">
    <h2 class="mb-3">Двойная аутентификация</h2>
    <div style="display: grid; gap: 8px;">
      <button @click="ongeneratetclick" class="btn btn-primary">Сгенерировать код (QR)</button>
      <div class="text-center" v-if="totp_url">
        <QrcodeVue :size="250" :value="totp_url" />
        <p class="mt-2 text-muted">Отсканируйте в Google Authenticator</p>
      </div>
      <div class="row g-2 mt-3">
        <div class="col"><input class="form-control" type="text" v-model="key" placeholder="Введите 6 цифр"></div>
        <div class="col-auto"><button @click="checkkey" class="btn btn-success">Проверить</button></div>
      </div>
      <div v-if="status" class="mt-2 fw-bold text-danger">{{ status }}</div>
    </div>
  </div>
</template>