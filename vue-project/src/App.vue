<script setup>
import NavBar from '@/components/NavBar.vue';
import useProfileStore from '@/stores/profileStore';
import { onBeforeMount } from 'vue';

const profileStore = useProfileStore();

onBeforeMount(() => {
  profileStore.fetchMe();
});
</script>

<template>
  <NavBar />
  <div class="container">
    <router-view />
  </div>
</template>