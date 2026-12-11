<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="doctor" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <div class="mb-4">
            <button class="btn btn-outline-secondary btn-sm mb-3" @click="$router.push('/doctor')">
              <i class="bi bi-arrow-left"></i> Back to Dashboard
            </button>
            <h2 class="fw-bold">Update Patient History</h2>
            <p class="text-muted">Recording treatment for: <strong class="text-dark">{{ patientName }}</strong></p>
          </div>

          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm" style="max-width: 800px;">
            <div class="card-body p-4">
              <form @submit.prevent="submitTreatment">
                <div class="mb-3">
                  <label class="form-label fw-bold">Diagnosis</label>
                  <textarea 
                    class="form-control" 
                    v-model="form.diagnosis" 
                    rows="3" 
                    required 
                    placeholder="Enter patient diagnosis (e.g., Viral Fever, Hypertension...)"
                  ></textarea>
                </div>

                <div class="mb-4">
                  <label class="form-label fw-bold">Prescription & Medication</label>
                  <textarea 
                    class="form-control" 
                    v-model="form.prescription" 
                    rows="4" 
                    required 
                    placeholder="Enter prescribed medicines, dosage, and duration..."
                  ></textarea>
                </div>

                <div class="d-flex justify-content-end">
                  <button type="button" class="btn btn-light me-2" @click="$router.push('/doctor')">Cancel</button>
                  <button type="submit" class="btn btn-success fw-bold" :disabled="isSubmitting">
                    <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                    Save & Mark Completed
                  </button>
                </div>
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
import { useRoute, useRouter } from 'vue-router';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const route = useRoute();
const router = useRouter();

const apptId = ref('');
const patientName = ref('Unknown Patient');
const isSubmitting = ref(false);
const message = ref('');
const alertType = ref('info');

const form = reactive({
  diagnosis: '',
  prescription: ''
});

onMounted(() => {

  if (route.query.apptId) {
    apptId.value = route.query.apptId;
    patientName.value = route.query.patientName || 'Patient';
  } else {

    router.push('/doctor');
  }
});

const submitTreatment = async () => {
  isSubmitting.value = true;
  message.value = '';

  try {
    await api.post(`/doctor/complete-appointment/${apptId.value}`, form);
    alertType.value = 'success';
    message.value = 'Treatment recorded successfully! Redirecting...';
    
    setTimeout(() => {
      router.push('/doctor');
    }, 1500);
  } catch (error) {
    alertType.value = 'danger';
    message.value = error.response?.data?.msg || 'Failed to save treatment.';
    isSubmitting.value = false;
  }
};
</script>