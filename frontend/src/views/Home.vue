<template>
  <div class="d-flex flex-column min-vh-100 bg-light">
    <Navbar />
    
    <header class="py-5 bg-primary text-white text-center position-relative overflow-hidden" style="background: linear-gradient(135deg, #0d6efd, #0a4ebd);">
      <div class="container py-5 z-1 position-relative">
        <i class="bi bi-heart-pulse display-1 mb-3 text-white-50"></i>
        <h1 class="display-4 fw-bold mb-3">Modern Healthcare at Your Fingertips</h1>
        <p class="lead mb-4 fw-light" style="max-width: 600px; margin: 0 auto;">
          Seamlessly connect patients with world-class doctors. Book appointments, manage medical histories, and streamline hospital operations all in one place.
        </p>
        
        <div v-if="!auth.isAuthenticated.value">
          <router-link to="/login" class="btn btn-light btn-lg px-5 py-3 fw-bold shadow-sm me-3 transition-hover">
            Login to Portal
          </router-link>
          <router-link to="/register" class="btn btn-outline-light btn-lg px-5 py-3 fw-bold transition-hover">
            Register as Patient
          </router-link>
        </div>
        <div v-else>
          <router-link :to="`/${auth.role.value}`" class="btn btn-light btn-lg px-5 py-3 fw-bold shadow-sm transition-hover">
            Go to My Dashboard <i class="bi bi-arrow-right ms-2"></i>
          </router-link>
        </div>
      </div>
    </header>

    <main class="container py-5 flex-grow-1">
      <div class="row g-4 py-4 row-cols-1 row-cols-lg-3">
        
        <div class="col d-flex align-items-start">
          <div class="icon-square bg-primary text-white flex-shrink-0 me-3 rounded-circle d-flex align-items-center justify-content-center shadow-sm" style="width: 60px; height: 60px; font-size: 1.5rem;">
            <i class="bi bi-person-heart"></i>
          </div>
          <div>
            <h3 class="fw-bold mb-2">For Patients</h3>
            <p class="text-muted">Find top specialists, book convenient time slots, and securely access your full medical history and prescriptions from anywhere.</p>
          </div>
        </div>

        <div class="col d-flex align-items-start">
          <div class="icon-square bg-success text-white flex-shrink-0 me-3 rounded-circle d-flex align-items-center justify-content-center shadow-sm" style="width: 60px; height: 60px; font-size: 1.5rem;">
            <i class="bi bi-clipboard2-pulse"></i>
          </div>
          <div>
            <h3 class="fw-bold mb-2">For Doctors</h3>
            <p class="text-muted">Manage your daily schedule effortlessly. Set custom availability, update patient records instantly, and automate your daily reminders.</p>
          </div>
        </div>

        <div class="col d-flex align-items-start">
          <div class="icon-square bg-dark text-white flex-shrink-0 me-3 rounded-circle d-flex align-items-center justify-content-center shadow-sm" style="width: 60px; height: 60px; font-size: 1.5rem;">
            <i class="bi bi-shield-lock"></i>
          </div>
          <div>
            <h3 class="fw-bold mb-2">For Admins</h3>
            <p class="text-muted">Total operational oversight. Manage hospital staff, monitor all active appointments, and generate detailed monthly activity reports.</p>
          </div>
        </div>

      </div>
    </main>

    <footer class="bg-white py-4 mt-auto border-top">
      <div class="container text-center text-muted small fw-bold">
        &copy; 2026 Hospital Management System. All rights reserved.
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/store/auth';
import Navbar from '@/components/Navbar.vue';

const auth = useAuthStore();
</script>

<style scoped>
.transition-hover {
  transition: all 0.3s ease;
}
.transition-hover:hover {
  transform: translateY(-3px);
  box-shadow: 0 .5rem 1rem rgba(0,0,0,.15)!important;
}
</style>