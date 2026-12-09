<script setup>
import { ref, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const categories = ref([])
const page = ref(1)
const totalCategories = ref(0)
const filterName = ref('')

async function fetchCategories() {
  const params = {
    page: page.value,
    name: filterName.value || undefined
  }
  const r = await axios.get('/api/categories/', { params })
  categories.value = r.data.results ? r.data.results : r.data
  totalCategories.value = r.data.count || r.data.length
}

function onFilterChange() {
  page.value = 1
  fetchCategories()
}

function resetFilters() {
  filterName.value = ''
  page.value = 1
  fetchCategories()
}

watch(page, () => { fetchCategories() })

const categoryToAdd = ref({ name: '' })
const categoryAddPictureRef = ref()
const categoryAddPicturePreviewUrl = ref()

function onCategoryAddPictureChange() {
  const f = categoryAddPictureRef.value.files[0]
  categoryAddPicturePreviewUrl.value = f ? URL.createObjectURL(f) : ''
}

async function onCategoryAdd() {
  const formData = new FormData()
  formData.set('name', categoryToAdd.value.name)
  if (categoryAddPictureRef.value.files[0]) {
    formData.append('picture', categoryAddPictureRef.value.files[0])
  }
  await axios.post('/api/categories/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  categoryToAdd.value = { name: '' }
  categoryAddPictureRef.value.value = ''
  categoryAddPicturePreviewUrl.value = ''
  await fetchCategories()
}

async function onCategoryRemove(cat) {
  await axios.delete(`/api/categories/${cat.id}/`)
  await fetchCategories()
}

const categoryToEdit = ref({})
const categoryEditPictureRef = ref()
const categoryEditPicturePreviewUrl = ref()

function onCategoryEditClick(cat) {
  categoryToEdit.value = { ...cat }
  categoryEditPicturePreviewUrl.value = ''
}

function onCategoryEditPictureChange() {
  const f = categoryEditPictureRef.value.files[0]
  categoryEditPicturePreviewUrl.value = f ? URL.createObjectURL(f) : ''
}

async function onCategoryUpdate() {
  const formData = new FormData()
  formData.set('name', categoryToEdit.value.name)
  if (categoryEditPictureRef.value.files[0]) {
    formData.append('picture', categoryEditPictureRef.value.files[0])
  }
  await axios.put(`/api/categories/${categoryToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  categoryEditPictureRef.value.value = ''
  categoryEditPicturePreviewUrl.value = ''
  await fetchCategories()
}

const imageViewerUrl = ref('')
function openImageViewer(url) {
  imageViewerUrl.value = url
  const modal = new bootstrap.Modal(document.getElementById('imageViewerModal'))
  modal.show()
}

const categoryStats = ref({})
async function fetchCategoryStats() {
  const r = await axios.get('/api/categories/stats/')
  categoryStats.value = r.data
}

onBeforeMount(async () => {
  await fetchCategories()
  await fetchCategoryStats() 
  await profileStore.checkOtpStatus()
})
</script>

<template>
  <h1>Категории</h1>
  
  <div v-if="profileStore.isAuthenticated">
    <div class="mb-3 fw-bold text-primary">
      Статистика: Всего записей: {{ categoryStats.count }} | 
      Минимальный ID: {{ categoryStats.min_id }} | 
      Максимальный ID: {{ categoryStats.max_id }}
    </div>

    <div class="mb-4 p-3 bg-light rounded border">
      <h6 class="fw-bold mb-3">Фильтры:</h6>
      <div class="d-flex flex-wrap gap-3 align-items-end">
        <div>
          <label class="form-label mb-1" style="font-size: 12px;">По названию</label>
          <input v-model="filterName" @input="onFilterChange" class="form-control" placeholder="Введите название" />
        </div>
        <div>
          <button class="btn btn-outline-secondary" @click="resetFilters">
            <i class="bi bi-eraser"></i> Сбросить
          </button>
        </div>
      </div>
    </div>

    <div v-if="!profileStore.isOtpGood" class="alert alert-warning">
      Для добавления или редактирования категорий пройдите <router-link to="/otp">двойную аутентификацию</router-link>.
    </div>
    <div v-else-if="!profileStore.isSuperuser && profileStore.userRole !== 1" class="alert alert-danger">
      У вас недостаточно прав для редактирования категорий (только для сотрудников).
    </div>
    
    <form v-if="profileStore.isOtpGood && (profileStore.isSuperuser || profileStore.userRole === 1)" @submit.prevent="onCategoryAdd" class="row g-2 mb-3">
      <div class="col-auto">
        <input v-model="categoryToAdd.name" class="form-control" placeholder="Название" required />
      </div>
      <div class="col-auto">
        <input class="form-control" type="file" ref="categoryAddPictureRef" @change="onCategoryAddPictureChange" />
      </div>
      <div class="col-auto" v-if="categoryAddPicturePreviewUrl">
        <img :src="categoryAddPicturePreviewUrl" style="max-height: 60px;" />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </form>

    <ul class="list-group">
      <li v-for="cat in categories" :key="cat.id"
          class="list-group-item d-flex justify-content-between align-items-center">
        <div class="d-flex align-items-center gap-3">
          <img v-if="cat.picture" :src="cat.picture"
               style="max-height: 60px; cursor: pointer;"
               @click="openImageViewer(cat.picture)" />
          <span>{{ cat.name }}</span>
        </div>
        
        <div>
          <div v-if="profileStore.isOtpGood && (profileStore.isSuperuser || profileStore.userRole === 1)">
            <button class="btn btn-success btn-sm me-1" @click="onCategoryEditClick(cat)"
              data-bs-toggle="modal" data-bs-target="#editCategoryModal">
              <i class="bi bi-pen-fill"></i>
            </button>
            <button class="btn btn-danger btn-sm" @click="onCategoryRemove(cat)">
              <i class="bi bi-x"></i>
            </button>
          </div>
          <span v-else class="text-muted">Нет доступа</span>
        </div>
      </li>
    </ul>

    <nav aria-label="Page navigation" class="mt-3">
      <ul class="pagination justify-content-center">
        <li class="page-item" :class="{ disabled: page === 1 }">
          <button class="page-link" @click="page -= 1">Назад</button>
        </li>
        <li class="page-item disabled">
          <span class="page-link">Страница {{ page }} (Всего: {{ totalCategories }})</span>
        </li>
        <li class="page-item" :class="{ disabled: categories.length < 10 }">
          <button class="page-link" @click="page += 1">Вперед</button>
        </li>
      </ul>
    </nav>
  </div>

  <div v-else class="alert alert-info mt-4">
    Пожалуйста, <router-link to="/login">войдите в систему</router-link>, чтобы просмотреть данные.
  </div>

  <div class="modal fade" id="editCategoryModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактировать категорию</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input v-model="categoryToEdit.name" class="form-control mb-2" />
          <img v-if="categoryToEdit.picture" :src="categoryToEdit.picture" style="max-height: 100px;" class="mb-2" />
          <input class="form-control mb-2" type="file" ref="categoryEditPictureRef" @change="onCategoryEditPictureChange" />
          <img v-if="categoryEditPicturePreviewUrl" :src="categoryEditPicturePreviewUrl" style="max-height: 100px;" />
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button class="btn btn-primary" @click="onCategoryUpdate" data-bs-dismiss="modal">Сохранить</button>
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