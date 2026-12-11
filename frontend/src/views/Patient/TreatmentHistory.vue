<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="patient" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-4 border-bottom">
            <h2 class="fw-bold">Medical History</h2>
            
            <button class="btn btn-outline-success fw-bold" @click="exportHistory" :disabled="isExporting">
              <span v-if="isExporting" class="spinner-border spinner-border-sm me-2"></span>
              <i v-else class="bi bi-filetype-csv me-2"></i>
              {{ isExporting ? 'Generating...' : 'Export History (CSV)' }}
            </button>
          </div>

          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm">
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Date</th>
                      <th>Doctor</th>
                      <th>Diagnosis</th>
                      <th>Prescription & Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="isLoading">
                      <td colspan="4" class="text-center py-4">
                        <div class="spinner-border text-primary" role="status"></div>
                      </td>
                    </tr>
                    <tr v-else-if="history.length === 0">
                      <td colspan="4" class="text-center py-4 text-muted">No completed treatments found in your history.</td>
                    </tr>
                    <tr v-for="record in history" :key="record.id">
                      <td class="fw-bold text-nowrap">{{ record.date }}</td>
                      <td class="text-nowrap">Dr. {{ record.doctor_name }}</td>
                      <td>{{ record.diagnosis }}</td>
                      <td><span class="text-muted">{{ record.prescription }}</span></td>
                    </tr>
                  </tbody>
                </table>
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

const history = ref([]);
const isLoading = ref(true);
const isExporting = ref(false);
const message = ref('');
const alertType = ref('info');

const fetchHistory = async () => {
  try {
  
    const response = await api.get('/patient/history');
    history.value = response.data;
  } catch (error) {
    console.error("Error fetching history", error);
  } finally {
    isLoading.value = false;
  }
};

const exportHistory = async () => {
  isExporting.value = true;
  message.value = '';
  try {
  
    await api.post('/patient/export-csv');
    alertType.value = 'success';
    message.value = 'Export started! You will receive a notification when your CSV is ready to download.';
  } catch (error) {
    alertType.value = 'danger';
    message.value = 'Failed to trigger export process.';
  } finally {
    isExporting.value = false;
  }
};

onMounted(() => {
  fetchHistory();
});
</script>