<template>
  <div class="container-fluid bg-light min-vh-100 d-flex align-items-center justify-content-center py-5">
    <div class="card shadow-sm border-0" style="width: 100%; max-width: 500px;">
      <div class="card-body p-5">
        <router-link to="/" class="btn btn-primary w-6py-2 fw-bold"><</router-link>
        <div class="text-center mb-4">
          <h3 class="fw-bold text-primary">Patient Registration</h3>
          <p class="text-muted">Create your account to book appointments</p>
        </div>

        <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

        <form @submit.prevent="handleRegister">
          <div class="mb-3">
            <label class="form-label">Username</label>
            <input type="text" class="form-control" v-model="form.username" required placeholder="Choose a username" />
          </div>
          
          <div class="mb-3">
            <label class="form-label">Password</label>
            <input type="password" class="form-control" v-model="form.password" required minlength="6" placeholder="Create a password (min 6 chars)" />
          </div>

          <div class="mb-3">
            <label class="form-label">Contact Number</label>
            <input type="tel" class="form-control" v-model="form.contact" required placeholder="e.g., +91 9876543210" />
          </div>

          <div class="mb-4">
            <label class="form-label">Address</label>
            <textarea class="form-control" v-model="form.address" rows="2" placeholder="Your full address"></textarea>
          </div>
          
          <button type="submit" class="btn btn-primary w-100 py-2 fw-bold" :disabled="isLoading">
            <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
            {{ isLoading ? 'Registering...' : 'Register' }}
          </button>
        </form>

        <div class="text-center mt-4">
          <p class="small text-muted mb-0">Already have an account?</p>
          <router-link to="/login" class="text-decoration-none fw-bold">Back to Login</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/services/api';
import Alert from '@/components/shared/Alert.vue';

const router = useRouter();

const form = reactive({
  username: '',
  password: '',
  contact: '',
  address: ''
});

const message = ref('');
const alertType = ref('info');
const isLoading = ref(false);

const handleRegister = async () => {
  isLoading.value = true;
  message.value = '';

  try {
    const response = await api.post('/auth/register', form);
    alertType.value = 'success';
    message.value = 'Registration successful! Redirecting to login...';
    

    setTimeout(() => {
      router.push('/login');
    }, 2000);

  } catch (error) {
    alertType.value = 'danger';
    if (error.response && error.response.data.msg) {
      message.value = error.response.data.msg;
    } else {
      message.value = 'Registration failed. Please try again.';
    }
  } finally {
    isLoading.value = false;
  }
};
</script>