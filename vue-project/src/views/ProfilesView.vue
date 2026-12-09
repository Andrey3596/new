<script setup>
import { ref, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()

const profiles = ref([])
const page = ref(1)
const totalProfiles = ref(0)
const filterUsername = ref('')
const filterRole = ref('')

const roleLabels = {
  0: 'Не определена',
  1: 'Сотрудник',
  2: 'Клиент',
}

async function fetchProfiles() {
  const params = {
    page: page.value,
    username: filterUsername.value || undefined,
    role: filterRole.value || undefined
  }
  const r = await axios.get('/api/profile/', { params })
  profiles.value = r.data.results ? r.data.results : r.data
  totalProfiles.value = r.data.count || r.data.length
}

function onFilterChange() {
  page.value = 1
  fetchProfiles()
}

function resetFilters() {
  filterUsername.value = ''
  filterRole.value = ''
  page.value = 1
  fetchProfiles()
}

watch(page, () => { fetchProfiles() })

onBeforeMount(fetchProfiles)
</script>

<template>
  <h1>Профили</h1>

  <div v-if="profileStore.isAuthenticated">
    <div class="mb-4 p-3 bg-light rounded border">
      <h6 class="fw-bold mb-3">Фильтры:</h6>
      <div class="d-flex flex-wrap gap-3 align-items-end">
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По юзернейму</label>
          <input v-model="filterUsername" @input="onFilterChange" class="form-control" placeholder="Введите ник" />
        </div>
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По роли</label>
          <select v-model="filterRole" @change="onFilterChange" class="form-select">
            <option value="">Все роли</option>
            <option v-for="(label, value) in roleLabels" :key="value" :value="value">{{ label }}</option>
          </select>
        </div>
        <div>
          <button class="btn btn-outline-secondary" @click="resetFilters">
            <i class="bi bi-eraser"></i> Сбросить
          </button>
        </div>
      </div>
    </div>

    <table class="table table-striped mt-3">
      <thead>
        <tr>
          <th>ID</th>
          <th>Пользователь</th>
          <th>Роль</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in profiles" :key="p.id">
          <td>{{ p.id }}</td>
          <td>{{ p.user ? p.user.username : '—' }}</td>
          <td>{{ roleLabels[p.role] }}</td>
        </tr>
      </tbody>
    </table>

    <nav aria-label="Page navigation">
      <ul class="pagination justify-content-center">
        <li class="page-item" :class="{ disabled: page === 1 }">
          <button class="page-link" @click="page -= 1">Назад</button>
        </li>
        <li class="page-item disabled">
          <span class="page-link">Страница {{ page }} (Всего: {{ totalProfiles }})</span>
        </li>
        <li class="page-item" :class="{ disabled: profiles.length < 10 }">
          <button class="page-link" @click="page += 1">Вперед</button>
        </li>
      </ul>
    </nav>
  </div>

  <div v-else class="alert alert-info mt-4">
    Пожалуйста, <router-link to="/login">войдите в систему</router-link>, чтобы просмотреть данные.
  </div>
</template>

<style scoped>
</style>