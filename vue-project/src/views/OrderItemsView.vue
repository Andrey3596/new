<script setup>
import { ref, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()

const orderItems = ref([])
const orders = ref([])
const dishes = ref([])
const page = ref(1)
const totalItems = ref(0)

const filterOrder = ref('')
const filterDishId = ref('')
const filterQuantity = ref('')
const filterPrice = ref('')

async function fetchOrderItems() {
  const params = {
    page: page.value,
    order: filterOrder.value || undefined,
    dish_id: filterDishId.value || undefined,
    quantity: filterQuantity.value || undefined,
    price: filterPrice.value || undefined
  }
  const r = await axios.get('/api/orderitems/', { params })
  orderItems.value = r.data.results ? r.data.results : r.data
  totalItems.value = r.data.count || r.data.length
}

async function fetchOrders() {
  const r = await axios.get('/api/orders/?page_size=1000')
  orders.value = r.data.results ? r.data.results : r.data
}

async function fetchDishes() {
  const r = await axios.get('/api/dishes/?page_size=1000')
  dishes.value = r.data.results ? r.data.results : r.data
}

function onFilterChange() {
  page.value = 1
  fetchOrderItems()
}

function resetFilters() {
  filterOrder.value = ''
  filterDishId.value = ''
  filterQuantity.value = ''
  filterPrice.value = ''
  page.value = 1
  fetchOrderItems()
}

watch(page, () => { fetchOrderItems() })

const itemToAdd = ref({ order_id: '', dish_name: '', quantity: 1, price: '' })

async function onItemAdd() {
  const dish = dishes.value.find(d => d.name === itemToAdd.value.dish_name)
  if (!dish) {
    alert("Блюдо с таким названием не найдено")
    return
  }
  await axios.post('/api/orderitems/', {
    order: itemToAdd.value.order_id,
    dish_id: dish.id,
    quantity: itemToAdd.value.quantity,
    price: itemToAdd.value.price || dish.price,
  })
  itemToAdd.value = { order_id: '', dish_name: '', quantity: 1, price: '' }
  await fetchOrderItems()
}

async function onItemRemove(item) {
  await axios.delete(`/api/orderitems/${item.id}/`)
  await fetchOrderItems()
}

const itemToEdit = ref({})

function onItemEditClick(item) {
  itemToEdit.value = {
    id: item.id,
    order: item.order,
    dish_id: item.dish ? item.dish.id : '',
    quantity: item.quantity,
    price: item.price,
  }
}

async function onItemUpdate() {
  await axios.put(`/api/orderitems/${itemToEdit.value.id}/`, {
    order: itemToEdit.value.order,
    dish_id: itemToEdit.value.dish_id,
    quantity: itemToEdit.value.quantity,
    price: itemToEdit.value.price,
  })
  await fetchOrderItems()
}

const itemStats = ref({})
async function fetchItemStats() {
  const r = await axios.get('/api/orderitems/stats/')
  itemStats.value = r.data
}

onBeforeMount(async () => {
  await fetchOrders()
  await fetchDishes()
  await fetchOrderItems()
  await fetchItemStats()
})
</script>

<template>
  <h1>Позиции заказа</h1>
  
  <div v-if="profileStore.isAuthenticated">
    <div class="mb-3 fw-bold text-primary">
      Статистика: Всего позиций: {{ itemStats.count }} | 
      Среднее кол-во: {{ itemStats.avg_quantity ? itemStats.avg_quantity.toFixed(2) : 0 }} | 
      Макс. кол-во: {{ itemStats.max_quantity }} | 
      Мин. кол-во: {{ itemStats.min_quantity }}
    </div>

    <div class="mb-4 p-3 bg-light rounded border">
      <h6 class="fw-bold mb-3">Фильтры:</h6>
      <div class="d-flex flex-wrap gap-3 align-items-end">
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По ID Заказа</label>
          <input v-model="filterOrder" @input="onFilterChange" type="number" class="form-control" placeholder="ID" />
        </div>
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По блюду</label>
          <select v-model="filterDishId" @change="onFilterChange" class="form-select">
            <option value="">Все блюда</option>
            <option v-for="d in dishes" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </div>
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">Кол-во (до)</label>
          <input v-model="filterQuantity" @input="onFilterChange" type="number" class="form-control" placeholder="Кол-во" />
        </div>
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">Цена (до)</label>
          <input v-model="filterPrice" @input="onFilterChange" type="number" class="form-control" placeholder="Цена" />
        </div>
        <div>
          <button class="btn btn-outline-secondary" @click="resetFilters">
            <i class="bi bi-eraser"></i> Сбросить
          </button>
        </div>
      </div>
    </div>

    <form @submit.prevent="onItemAdd" class="row g-2 mb-3">
      <div class="col">
        <input v-model="itemToAdd.order_id" list="orders-list" type="number" class="form-control" placeholder="ID заказа" required />
        <datalist id="orders-list">
          <option v-for="o in orders" :key="o.id" :value="o.id"></option>
        </datalist>
      </div>
      <div class="col">
        <input v-model="itemToAdd.dish_name" list="dishes-list" class="form-control" placeholder="Название блюда" required />
        <datalist id="dishes-list">
          <option v-for="d in dishes" :key="d.id" :value="d.name"></option>
        </datalist>
      </div>
      <div class="col">
        <input v-model="itemToAdd.quantity" type="number" class="form-control" placeholder="Кол-во" />
      </div>
      <div class="col">
        <input v-model="itemToAdd.price" class="form-control" placeholder="Цена (авто)" />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </form>

    <table class="table table-striped">
      <thead>
        <tr>
          <th>ID</th>
          <th>Заказ</th>
          <th>Блюдо</th>
          <th>Кол-во</th>
          <th>Цена</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in orderItems" :key="item.id">
          <td>{{ item.id }}</td>
          <td>#{{ item.order }}</td>
          <td>{{ item.dish ? item.dish.name : '—' }}</td>
          <td>{{ item.quantity }}</td>
          <td>{{ item.price }}</td>
          <td>
            <button class="btn btn-success btn-sm me-1" @click="onItemEditClick(item)"
                    data-bs-toggle="modal" data-bs-target="#editItemModal"><i class="bi bi-pen-fill"></i></button>
            <button class="btn btn-danger btn-sm" @click="onItemRemove(item)"><i class="bi bi-x"></i></button>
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
          <span class="page-link">Страница {{ page }} (Всего: {{ totalItems }})</span>
        </li>
        <li class="page-item" :class="{ disabled: orderItems.length < 10 }">
          <button class="page-link" @click="page += 1">Вперед</button>
        </li>
      </ul>
    </nav>
  </div>

  <div v-else class="alert alert-info mt-4">
    Пожалуйста, <router-link to="/login">войдите в систему</router-link>, чтобы просмотреть данные.
  </div>

  <div class="modal fade" id="editItemModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактировать позицию</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <select v-model="itemToEdit.order" class="form-select mb-2">
            <option v-for="o in orders" :key="o.id" :value="o.id">Заказ #{{ o.id }}</option>
          </select>
          <select v-model="itemToEdit.dish_id" class="form-select mb-2">
            <option v-for="d in dishes" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
          <input v-model="itemToEdit.quantity" type="number" class="form-control mb-2" placeholder="Кол-во" />
          <input v-model="itemToEdit.price" class="form-control" placeholder="Цена" />
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button class="btn btn-primary" @click="onItemUpdate" data-bs-dismiss="modal">Сохранить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>