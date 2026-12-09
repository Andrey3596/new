<script setup>
import { ref, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()

const dishes = ref([])
const categories = ref([])
const currentUser = ref({})
const allProfiles = ref([])

const selectedUserId = ref('') 
const filterName = ref('')
const filterPrice = ref('')
const filterCategoryId = ref('')
const page = ref(1)
const totalDishes = ref(0)

const dishStats = ref({}) 

async function fetchMeAndProfiles() {
  const me = await axios.get('/api/profile/me/')
  currentUser.value = me.data
  
  if (currentUser.value.is_superuser) {
    const profiles = await axios.get('/api/profile/')
    allProfiles.value = profiles.data.results ? profiles.data.results : profiles.data 
  }
}

async function fetchDishes() {
  const params = {
    page: page.value,
    name: filterName.value || undefined,
    price: filterPrice.value || undefined,
    category_id: filterCategoryId.value || undefined,
    user: selectedUserId.value || undefined
  }
    
  const r = await axios.get('/api/dishes/', { params })
  
  dishes.value = r.data.results
  totalDishes.value = r.data.count
}

function onFilterChange() {
  page.value = 1
  fetchDishes()
}

function resetFilters() {
  filterName.value = ''
  filterPrice.value = ''
  filterCategoryId.value = ''
  selectedUserId.value = ''
  page.value = 1
  fetchDishes()
}

watch(page, () => {
  fetchDishes()
})

async function fetchCategories() {
  const r = await axios.get('/api/categories/')
  categories.value = r.data.results ? r.data.results : r.data
}

async function fetchDishStats() {
  const r = await axios.get('/api/dishes/stats/')
  dishStats.value = r.data
}

async function exportToExcel() {
  const r = await axios.get('/api/dishes/export/', { responseType: 'blob' })
  const url = window.URL.createObjectURL(new Blob([r.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', 'dishes_export.xlsx')
  document.body.appendChild(link)
  link.click()
  link.remove()
}

const dishToAdd = ref({ name: '', description: '', price: '', category_id: '' })
const dishAddPictureRef = ref()
const dishAddPicturePreviewUrl = ref()

function onDishAddPictureChange() {
  const f = dishAddPictureRef.value.files[0]
  dishAddPicturePreviewUrl.value = f ? URL.createObjectURL(f) : ''
}

async function onDishAdd() {
  const formData = new FormData()
  formData.set('name', dishToAdd.value.name)
  formData.set('description', dishToAdd.value.description)
  formData.set('price', dishToAdd.value.price)
  formData.set('category_id', dishToAdd.value.category_id)
  if (dishAddPictureRef.value.files[0]) {
    formData.append('picture', dishAddPictureRef.value.files[0])
  }

  await axios.post('/api/dishes/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

  dishToAdd.value = { name: '', description: '', price: '', category_id: '' }
  dishAddPictureRef.value.value = ''
  dishAddPicturePreviewUrl.value = ''
  await fetchDishes()
}

async function onDishRemove(dish) {
  await axios.delete(`/api/dishes/${dish.id}/`)
  await fetchDishes()
}

const dishToEdit = ref({})
const dishEditPictureRef = ref()
const dishEditPicturePreviewUrl = ref()

function onDishEditClick(dish) {
  dishToEdit.value = {
    id: dish.id,
    name: dish.name,
    description: dish.description,
    price: dish.price,
    category_id: dish.category ? dish.category.id : '',
    picture: dish.picture,
  }
  dishEditPicturePreviewUrl.value = ''
}

function onDishEditPictureChange() {
  const f = dishEditPictureRef.value.files[0]
  dishEditPicturePreviewUrl.value = f ? URL.createObjectURL(f) : ''
}

async function onDishUpdate() {
  const formData = new FormData()
  formData.set('name', dishToEdit.value.name)
  formData.set('description', dishToEdit.value.description)
  formData.set('price', dishToEdit.value.price)
  formData.set('category_id', dishToEdit.value.category_id)
  if (dishEditPictureRef.value.files[0]) {
    formData.append('picture', dishEditPictureRef.value.files[0])
  }

  await axios.put(`/api/dishes/${dishToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

  dishEditPictureRef.value.value = ''
  dishEditPicturePreviewUrl.value = ''
  await fetchDishes()
}

const imageViewerUrl = ref('')
function openImageViewer(url) {
  imageViewerUrl.value = url
  const modal = new bootstrap.Modal(document.getElementById('imageViewerModal'))
  modal.show()
}

const albumDish = ref({})
const albumUploadRef = ref()

function openAlbumManager(dish) {
  albumDish.value = dish
  const modal = new bootstrap.Modal(document.getElementById('albumManagerModal'))
  modal.show()
}

async function refreshAlbumData() {
  if (!albumDish.value.id) return
  const r = await axios.get(`/api/dishes/${albumDish.value.id}/`)
  albumDish.value = r.data
  const index = dishes.value.findIndex(d => d.id === albumDish.value.id)
  if (index !== -1) {
    dishes.value[index] = r.data
  }
}

async function onAlbumUpload() {
  const files = albumUploadRef.value.files
  if (!files.length) return

  for (const file of files) {
    const formData = new FormData()
    formData.append('dish', albumDish.value.id)
    formData.append('picture', file)
    
    await axios.post('/api/dishimages/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  }

  albumUploadRef.value.value = ''
  await refreshAlbumData()
}

async function onAlbumPhotoRemove(photo) {
  await axios.delete(`/api/dishimages/${photo.id}/`)
  await refreshAlbumData()
}

onBeforeMount(async () => {
  await fetchMeAndProfiles() 
  await fetchCategories()
  await fetchDishes()
  await fetchDishStats()
  await profileStore.checkOtpStatus()
})
</script>

<template>
  <h1>Блюда</h1>
  
  <div v-if="profileStore.isAuthenticated">
    <div class="mb-3 fw-bold text-primary">
      Статистика: Всего блюд: {{ dishStats.count }} | 
      Средняя цена: {{ dishStats.avg_price ? dishStats.avg_price.toFixed(2) : 0 }} | 
      Макс. цена: {{ dishStats.max_price }} | 
      Мин. цена: {{ dishStats.min_price }}
    </div>
    
    <div class="mb-3">
      <button class="btn btn-success" @click="exportToExcel">
        <i class="bi bi-file-earmark-excel"></i> Скачать в Excel
      </button>
    </div>

    <div class="mb-4 p-3 bg-light rounded border">
      <h6 class="fw-bold mb-3">Фильтры:</h6>
      <div class="d-flex flex-wrap gap-3 align-items-end">
        
        <div v-if="currentUser.is_superuser">
          <label class="form-label mb-1" style="font-size: 12px;">По автору</label>
          <select v-model="selectedUserId" @change="onFilterChange" class="form-select">
            <option value="">Все пользователи</option>
            <option v-for="profile in allProfiles" :key="profile.id" :value="profile.user.id">
              {{ profile.user.username }}
            </option>
          </select>
        </div>

        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По названию</label>
          <input v-model="filterName" @input="onFilterChange" class="form-control" placeholder="Введите название" />
        </div>

        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По цене (до)</label>
          <input v-model="filterPrice" @input="onFilterChange" type="number" class="form-control" placeholder="Цена" />
        </div>

        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По категории</label>
          <select v-model="filterCategoryId" @change="onFilterChange" class="form-select">
            <option value="">Все категории</option>
            <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
          </select>
        </div>

        <div>
          <button class="btn btn-outline-secondary" @click="resetFilters">
            <i class="bi bi-eraser"></i> Сбросить
          </button>
        </div>
        
      </div>
    </div>

    <div v-if="!profileStore.isOtpGood" class="alert alert-warning">
      Для добавления или редактирования блюд пройдите <router-link to="/otp">двойную аутентификацию</router-link>.
    </div>
    <div v-else-if="!profileStore.isSuperuser && profileStore.userRole !== 1" class="alert alert-danger">
      У вас недостаточно прав для редактирования блюд (только для сотрудников).
    </div>

    <form v-if="profileStore.isOtpGood && (profileStore.isSuperuser || profileStore.userRole === 1)" @submit.prevent="onDishAdd" class="row g-2 mb-3">
      <div class="col">
        <input v-model="dishToAdd.name" class="form-control" placeholder="Название" required />
      </div>
      <div class="col">
        <input v-model="dishToAdd.description" class="form-control" placeholder="Описание" />
      </div>
      <div class="col">
        <input v-model="dishToAdd.price" class="form-control" placeholder="Цена" required />
      </div>
      <div class="col">
        <select v-model="dishToAdd.category_id" class="form-select" required>
          <option value="" disabled>Категория</option>
          <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
        </select>
      </div>
      <div class="col-auto">
        <input class="form-control" type="file" ref="dishAddPictureRef" @change="onDishAddPictureChange" />
      </div>
      <div class="col-auto" v-if="dishAddPicturePreviewUrl">
        <img :src="dishAddPicturePreviewUrl" style="max-height: 60px;" />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </form>

    <table class="table table-striped">
      <thead>
        <tr>
          <th>ID</th>
          <th>Фото</th>
          <th>Название</th>
          <th>Описание</th>
          <th>Цена</th>
          <th>Категория</th>
          <th>Автор</th>
          <th>Альбом</th> 
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="dish in dishes" :key="dish.id">
          <td>{{ dish.id }}</td>
          <td>
            <img v-if="dish.picture" :src="dish.picture"
                 style="max-height: 60px; cursor: pointer;"
                 @click="openImageViewer(dish.picture)" />
          </td>
          <td>{{ dish.name }}</td>
          <td>{{ dish.description }}</td>
          <td>{{ dish.price }}</td>
          <td>{{ dish.category ? dish.category.name : '—' }}</td>
          <td>{{ dish.user ? dish.user.username : '—' }}</td>
          
          <td>
            <div class="d-flex flex-wrap gap-1">
              <img v-for="img in dish.images" 
                   :key="img.id" 
                   :src="img.picture" 
                   style="max-height: 50px; cursor: pointer;" 
                   @click="openImageViewer(img.picture)" />
            </div>
          </td>

          <td>
            <div v-if="profileStore.isOtpGood && (profileStore.isSuperuser || profileStore.userRole === 1)">
              <button class="btn btn-info btn-sm me-1" @click="openAlbumManager(dish)" title="Альбом">
                <i class="bi bi-images"></i>
              </button>
              <button class="btn btn-success btn-sm me-1" @click="onDishEditClick(dish)"
                      data-bs-toggle="modal" data-bs-target="#editDishModal"><i class="bi bi-pen-fill"></i></button>
              <button class="btn btn-danger btn-sm" @click="onDishRemove(dish)"><i class="bi bi-x"></i></button>
            </div>
            <span v-else class="text-muted">Нет доступа</span>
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
          <span class="page-link">Страница {{ page }} (Всего: {{ totalDishes }})</span>
        </li>
        <li class="page-item" :class="{ disabled: dishes.length < 10 }">
          <button class="page-link" @click="page += 1">Вперед</button>
        </li>
      </ul>
    </nav>
  </div>

  <div v-else class="alert alert-info mt-4">
    Пожалуйста, <router-link to="/login">войдите в систему</router-link>, чтобы просмотреть данные.
  </div>

  <div class="modal fade" id="editDishModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактировать блюдо</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input v-model="dishToEdit.name" class="form-control mb-2" placeholder="Название" />
          <input v-model="dishToEdit.description" class="form-control mb-2" placeholder="Описание" />
          <input v-model="dishToEdit.price" class="form-control mb-2" placeholder="Цена" />
          <select v-model="dishToEdit.category_id" class="form-select mb-2">
            <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
          </select>
          <img v-if="dishToEdit.picture" :src="dishToEdit.picture" style="max-height: 100px;" class="mb-2" />
          <input class="form-control mb-2" type="file" ref="dishEditPictureRef" @change="onDishEditPictureChange" />
          <img v-if="dishEditPicturePreviewUrl" :src="dishEditPicturePreviewUrl" style="max-height: 100px;" />
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button class="btn btn-primary" @click="onDishUpdate" data-bs-dismiss="modal">Сохранить</button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="albumManagerModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Альбом: {{ albumDish.name }}</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-4">
            <label class="form-label">Добавить фото (можно выбрать сразу несколько):</label>
            <input class="form-control" type="file" multiple ref="albumUploadRef" />
            <button class="btn btn-primary mt-2" @click="onAlbumUpload">Загрузить</button>
          </div>
          <div class="d-flex flex-wrap gap-3">
            <div v-for="photo in albumDish.images" :key="photo.id" class="text-center">
              <img :src="photo.picture" style="max-height: 100px; cursor: pointer;" class="mb-1" @click="openImageViewer(photo.picture)" />
              <br>
              <button class="btn btn-danger btn-sm" @click="onAlbumPhotoRemove(photo)">Удалить</button>
            </div>
            <div v-if="!albumDish.images || !albumDish.images.length" class="text-muted">
              В альбоме пока нет фотографий.
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="imageViewerModal" tabindex="-1">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Просмотр изображения</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body text-center">
          <img :src="imageViewerUrl" style="max-width: 100%; max-height: 75vh;" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>