<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="patient" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Edit My Profile</h2>
          
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm" style="max-width: 600px;">
            <div class="card-body p-4">
              <form @submit.prevent="updateProfile">
                <div class="mb-3">
                  <label class="form-label fw-bold">Contact Number</label>
                  <input type="text" class="form-control" v-model="form.contact" placeholder="Update your phone number" />
                </div>
                
                <div class="mb-4">
                  <label class="form-label fw-bold">Address</label>
                  <textarea class="form-control" v-model="form.address" rows="3" placeholder="Update your address"></textarea>
                </div>

                <button type="submit" class="btn btn-primary fw-bold px-4" :disabled="isSubmitting">
                  <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                  Save Changes
                </button>
              </form>
            </div>
          </div>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const form = reactive({ contact: '', address: '' });
const message = ref('');
const alertType = ref('info');
const isSubmitting = ref(false);

const fetchProfile = async () => {
  try {
    const response = await api.get('/patient/profile');
    form.contact = response.data.contact;
    form.address = response.data.address;
  } catch (error) {
    console.error("Failed to load profile");
  }
};

const updateProfile = async () => {
  isSubmitting.value = true;
  message.value = '';
  try {
    await api.put('/patient/profile', form);
    alertType.value = 'success';
    message.value = 'Profile updated successfully!';
  } catch (error) {
    alertType.value = 'danger';
    message.value = 'Failed to update profile.';
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(() => { fetchProfile(); });
</script>