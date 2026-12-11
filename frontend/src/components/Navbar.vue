<template>
  <nav class="navbar navbar-expand-lg navbar-dark shadow-sm sticky-top" style="background: linear-gradient(135deg, #0d6efd, #0b5ed7);">
    <div class="container-fluid px-4">
      <router-link class="navbar-brand fw-bold d-flex align-items-center" to="/">
        <i class="bi bi-hospital-fill fs-3 me-2 text-white"></i>
        <span class="fs-4 tracking-tight">HMS Portal</span>
      </router-link>
      
      <button class="navbar-toggler border-0 shadow-none" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ms-auto align-items-center py-2 py-lg-0">
          <li class="nav-item mb-2 mb-lg-0" v-if="auth.isAuthenticated.value">
            <div class="d-flex align-items-center bg-white bg-opacity-10 rounded-pill px-3 py-1 me-lg-3 border border-light border-opacity-25">
              <i class="bi bi-person-circle fs-5 me-2 text-light"></i>
              <span class="text-white">
                Hi, <span class="fw-bold">{{ auth.user.value?.username }}</span> 
              </span>
              <span class="badge bg-light text-primary ms-2 rounded-pill px-2 text-capitalize shadow-sm">
                {{ auth.role.value }}
              </span>
            </div>
          </li>
          <li class="nav-item" v-if="auth.isAuthenticated.value">
            <button @click="handleLogout" class="btn btn-light rounded-pill px-4 fw-bold shadow-sm transition-hover">
              <i class="bi bi-box-arrow-right me-1"></i> Logout
            </button>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/store/auth';

const router = useRouter();
const auth = useAuthStore();

const handleLogout = () => {
  auth.logout();         
  router.push('/login'); 
};
</script>

<style scoped>
.transition-hover {
  transition: all 0.2s ease-in-out;
}
.transition-hover:hover {
  transform: scale(1.05);
}
</style>