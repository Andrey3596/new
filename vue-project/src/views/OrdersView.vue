<script setup>
import { ref, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()

const orders = ref([])
const profiles = ref([])
const page = ref(1)
const totalOrders = ref(0)
const filterStatus = ref('')
const filterAmount = ref('')

const statuses = [
  { value: 'processing', label: 'В обработке' },
  { value: 'ready',      label: 'Готово' },
  { value: 'completed',  label: 'Завершён' },
  { value: 'cancelled',  label: 'Отменён' },
]

async function fetchOrders() {
  const params = {
    page: page.value,
    status: filterStatus.value || undefined,
    total_amount: filterAmount.value || undefined
  }
  const r = await axios.get('/api/orders/', { params })
  orders.value = r.data.results ? r.data.results : r.data
  totalOrders.value = r.data.count || r.data.length
}

async function fetchProfiles() {
  const r = await axios.get('/api/profile/?page_size=1000')
  profiles.value = r.data.results ? r.data.results : r.data
}

function onFilterChange() {
  page.value = 1
  fetchOrders()
}

function resetFilters() {
  filterStatus.value = ''
  filterAmount.value = ''
  page.value = 1
  fetchOrders()
}

watch(page, () => { fetchOrders() })

const orderToAdd = ref({ user_name: '', status: 'processing', total_amount: '0.00' })

async function onOrderAdd() {
  const profile = profiles.value.find(p => p.user.username === orderToAdd.value.user_name)
  if (!profile) {
    alert("Пользователь с таким ником не найден")
    return
  }
  await axios.post('/api/orders/', {
    user_id: profile.id,
    status: orderToAdd.value.status,
    total_amount: orderToAdd.value.total_amount,
  })
  orderToAdd.value = { user_name: '', status: 'processing', total_amount: '0.00' }
  await fetchOrders()
}

async function onOrderRemove(order) {
  await axios.delete(`/api/orders/${order.id}/`)
  await fetchOrders()
}

const orderToEdit = ref({})

function onOrderEditClick(order) {
  orderToEdit.value = {
    id: order.id,
    user_id: order.user ? order.user.id : '',
    status: order.status,
    total_amount: order.total_amount,
  }
}

async function onOrderUpdate() {
  await axios.put(`/api/orders/${orderToEdit.value.id}/`, {
    user_id: orderToEdit.value.user_id,
    status: orderToEdit.value.status,
    total_amount: orderToEdit.value.total_amount,
  })
  await fetchOrders()
}

const orderStats = ref({})
async function fetchOrderStats() {
  const r = await axios.get('/api/orders/stats/')
  orderStats.value = r.data
}

onBeforeMount(async () => {
  await fetchProfiles()
  await fetchOrders()
  await fetchOrderStats() 
})
</script>

<template>
  <h1>Заказы</h1>

  <div v-if="profileStore.isAuthenticated">
    <div class="mb-3 fw-bold text-primary">
      Статистика: Всего заказов: {{ orderStats.count }} | 
      Средняя сумма: {{ orderStats.avg_amount ? orderStats.avg_amount.toFixed(2) : 0 }} | 
      Макс. сумма: {{ orderStats.max_amount }} | 
      Мин. сумма: {{ orderStats.min_amount }}
    </div>

    <div class="mb-4 p-3 bg-light rounded border">
      <h6 class="fw-bold mb-3">Фильтры:</h6>
      <div class="d-flex flex-wrap gap-3 align-items-end">
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По статусу</label>
          <select v-model="filterStatus" @change="onFilterChange" class="form-select">
            <option value="">Все статусы</option>
            <option v-for="s in statuses" :key="s.value" :value="s.value">{{ s.label }}</option>
          </select>
        </div>
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По сумме (до)</label>
          <input v-model="filterAmount" @input="onFilterChange" type="number" class="form-control" placeholder="Сумма" />
        </div>
        <div>
          <button class="btn btn-outline-secondary" @click="resetFilters">
            <i class="bi bi-eraser"></i> Сбросить
          </button>
        </div>
      </div>
    </div>

    <form @submit.prevent="onOrderAdd" class="row g-2 mb-3">
      <div class="col">
        <input v-model="orderToAdd.user_name" list="profiles-list" class="form-control" placeholder="Начните вводить ник" required />
        <datalist id="profiles-list">
          <option v-for="p in profiles" :key="p.id" :value="p.user.username"></option>
        </datalist>
      </div>
      <div class="col">
        <select v-model="orderToAdd.status" class="form-select">
          <option v-for="s in statuses" :key="s.value" :value="s.value">{{ s.label }}</option>
        </select>
      </div>
      <div class="col">
        <input v-model="orderToAdd.total_amount" class="form-control" placeholder="Сумма" />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </form>

    <table class="table table-striped">
      <thead>
        <tr>
          <th>ID</th>
          <th>Пользователь</th>
          <th>Дата</th>
          <th>Статус</th>
          <th>Сумма</th>
          <th>Позиции</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="order in orders" :key="order.id">
          <td>{{ order.id }}</td>
          <td>{{ order.user && order.user.user ? order.user.user.username : '—' }}</td>
          <td>{{ order.created_at }}</td>
          <td>{{ order.status }}</td>
          <td>{{ order.total_amount }}</td>
          <td>{{ order.items ? order.items.length : 0 }}</td>
          <td>
            <button class="btn btn-success btn-sm me-1" @click="onOrderEditClick(order)"
                    data-bs-toggle="modal" data-bs-target="#editOrderModal"><i class="bi bi-pen-fill"></i></button>
            <button class="btn btn-danger btn-sm" @click="onOrderRemove(order)"><i class="bi bi-x"></i></button>
          </td>
        </tr>
      </tbody>
    </table>

    <nav aria-label="Page navigation">
      <ul class="pagination justify-content-center">
        <li class="page-item" :class="{ disabled: page === 1 }">
          <button class="page-link" @click="page -= 1">Назад</button>
        </li>
        <li class="page-item disabled">
          <span class="page-link">Страница {{ page }} (Всего: {{ totalOrders }})</span>
        </li>
        <li class="page-item" :class="{ disabled: orders.length < 10 }">
          <button class="page-link" @click="page += 1">Вперед</button>
        </li>
      </ul>
    </nav>
  </div>

  <div v-else class="alert alert-info mt-4">
    Пожалуйста, <router-link to="/login">войдите в систему</router-link>, чтобы просмотреть данные.
  </div>

  <div class="modal fade" id="editOrderModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактировать заказ</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <select v-model="orderToEdit.user_id" class="form-select mb-2">
            <option v-for="p in profiles" :key="p.id" :value="p.id">{{ p.user.username }}</option>
          </select>
          <select v-model="orderToEdit.status" class="form-select mb-2">
            <option v-for="s in statuses" :key="s.value" :value="s.value">{{ s.label }}</option>
          </select>
          <input v-model="orderToEdit.total_amount" class="form-control" placeholder="Сумма" />
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button class="btn btn-primary" @click="onOrderUpdate" data-bs-dismiss="modal">Сохранить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>