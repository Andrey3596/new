<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue';

const totp_url = ref("");
const key = ref("");
const status = ref("");

async function ongeneratetclick() {
  let r = await axios.post('/api/profile/refresh-totp/');
  totp_url.value = r.data.url;
}

async function checkkey() {
  let r = await axios.post('/api/profile/validate-totp/', {
    key: key.value
  });
  status.value = r.data.status;
}
</script>

<template>
  <div class="container mt-4" style="max-width: 400px;">
    <h2 class="mb-3">Двойная аутентификация</h2>
    <div style="display: grid; gap: 8px;">
      <button @click="ongeneratetclick" class="btn btn-primary">Сгенерировать код (QR)</button>
      
      <div class="text-center" v-if="totp_url">
        <QrcodeVue :size="250" :value="totp_url" />
      </div>
      
      <div class="row g-2 mt-3">
        <div class="col">
          <input class="form-control" type="text" v-model="key" placeholder="Введите 6 цифр">
        </div>
        <div class="col-auto">
          <button @click="checkkey" class="btn btn-success">Проверить</button>
        </div>
      </div>
      
      <div v-if="status" class="mt-2 fw-bold">{{ status }}</div>
    </div>
  </div>
</template>