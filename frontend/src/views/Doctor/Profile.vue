<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="doctor" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Edit Profile Card</h2>
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="row">
            <div class="col-md-6 mb-4">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-white py-3"><h5 class="mb-0 fw-bold">Update Details</h5></div>
                <div class="card-body">
                  <form @submit.prevent="saveProfile">
                    <div class="mb-3">
                      <label class="form-label text-muted">Specialization / Tagline</label>
                      <input type="text" class="form-control" v-model="profile.specialization" required>
                    </div>
                    <div class="mb-4">
                      <label class="form-label text-muted">Years of Experience</label>
                      <input type="number" class="form-control" v-model="profile.experience" min="0" required>
                    </div>
                    <button type="submit" class="btn btn-primary w-100 fw-bold">
                      <i class="bi bi-save me-2"></i>Save Profile
                    </button>
                  </form>
                </div>
              </div>
            </div>

            <div class="col-md-6 mb-4">
              <h6 class="text-muted mb-3 fw-bold">Live Patient Preview</h6>
              <div class="card border-0 shadow-sm border-start border-primary border-4" style="max-width: 350px;">
                <div class="card-body p-4 text-center">
                  <div class="mb-3">
                    <div class="bg-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center" style="width: 80px; height: 80px; font-size: 2rem;">
                      <i class="bi bi-person-badge"></i>
                    </div>
                  </div>
                  <h4 class="fw-bold mb-1">Dr. {{ profile.name }}</h4>
                  <p class="text-primary fw-bold mb-2">{{ profile.department }}</p>
                  <span class="badge bg-light text-dark border mb-3 px-3 py-2">
                    {{ profile.specialization }}
                  </span>
                  <div class="d-flex justify-content-center text-muted small fw-bold">
                    <span><i class="bi bi-briefcase me-1"></i> {{ profile.experience }} Years Exp.</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const profile = ref({ name: '', department: '', specialization: '', experience: 0 });
const message = ref('');
const alertType = ref('info');

const fetchProfile = async () => {
  try {
    const res = await api.get('/doctor/profile');
    profile.value = res.data;
  } catch (err) { console.error(err); }
};

const saveProfile = async () => {
  try {
    const res = await api.put('/doctor/profile', {
      specialization: profile.value.specialization,
      experience: profile.value.experience
    });
    message.value = res.data.msg; alertType.value = 'success';
  } catch (err) {
    message.value = "Failed to update profile"; alertType.value = 'danger';
  }
};

onMounted(() => fetchProfile());
</script>