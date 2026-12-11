<template>
  <div class="container-fluid bg-light min-vh-100 d-flex align-items-center justify-content-center">
    <div class="card shadow-sm border-0" style="width: 100%; max-width: 400px;">
      <div class="card-body p-5">
        <router-link to="/" class="btn btn-primary w-6py-2 fw-bold"><</router-link>
        <div class="text-center mb-4">
          <i class="bi bi-hospital fs-1 text-primary"></i>
          <h3 class="fw-bold mt-2">HMS Portal</h3>
          <p class="text-muted">Sign in to your account</p>
        </div>

        <Alert v-if="errorMessage" type="danger" :message="errorMessage" @close="errorMessage = ''" />

        <form @submit.prevent="handleLogin">
          <div class="mb-3">
            <label for="username" class="form-label">Username</label>
            <input type="text" class="form-control" id="username" v-model="form.username" required placeholder="Enter username" />
          </div>
          
          <div class="mb-4">
            <label for="password" class="form-label">Password</label>
            <input type="password" class="form-control" id="password" v-model="form.password" required placeholder="Enter password" />
          </div>
          
          <button type="submit" class="btn btn-primary w-100 py-2 fw-bold" :disabled="isLoading">
            <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
            {{ isLoading ? 'Signing In...' : 'Login' }}
          </button>
        </form>

        <div class="text-center mt-4">
          <p class="small text-muted mb-0">New patient?</p>
          <router-link to="/register" class="text-decoration-none fw-bold">Register an account</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/services/api';
import { useAuthStore } from '@/store/auth';
import Alert from '@/components/shared/Alert.vue';

const router = useRouter();
const authStore = useAuthStore();

const form = reactive({
  username: '',
  password: ''
});

const errorMessage = ref('');
const isLoading = ref(false);

const handleLogin = async () => {
  isLoading.value = true;
  errorMessage.value = '';

  try {
    const response = await api.post('/auth/login', form);
    

    authStore.setLogin(response.data.access_token, {
      username: response.data.username,
      role: response.data.role
    });

    if (response.data.role === 'admin') router.push('/admin');
    else if (response.data.role === 'doctor') router.push('/doctor');
    else router.push('/patient');

  } catch (error) {
    if (error.response && error.response.data.msg) {
      errorMessage.value = error.response.data.msg;
    } else {
      errorMessage.value = 'Failed to connect to the server.';
    }
  } finally {
    isLoading.value = false;
  }
};
</script>