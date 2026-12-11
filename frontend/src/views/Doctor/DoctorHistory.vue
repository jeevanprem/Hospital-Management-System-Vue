<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="doctor" />
        </div>
        
        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center mb-4">
            <h2 class="fw-bold mb-0"><i class="bi bi-clock-history me-2"></i>My Treatment History</h2>
          </div>
          
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm mb-4 bg-light">
            <div class="card-body d-flex flex-column flex-md-row align-items-center justify-content-between p-3">
              <div class="mb-2 mb-md-0">
                <h6 class="fw-bold mb-0 text-muted"><i class="bi bi-envelope-arrow-up me-2"></i>Export Monthly Report</h6>
                <small class="text-muted">Select a month to receive a PDF summary via email.</small>
              </div>
              
              <div class="d-flex gap-2 w-100 w-md-auto" style="max-width: 350px;">
                <input type="month" class="form-control" v-model="selectedMonth" :max="currentMonthMax">
                
                <button 
                  class="btn btn-success fw-bold d-flex align-items-center" 
                  @click="triggerExport" 
                  :disabled="isExporting || !selectedMonth"
                >
                  <span v-if="isExporting" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="bi bi-file-earmark-pdf me-2"></i>
                  Export
                </button>
              </div>
            </div>
          </div>
          
          <div class="card border-0 shadow-sm">
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Date</th>
                      <th>Patient Name</th>
                      <th>Diagnosis</th>
                      <th>Prescription</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="history.length === 0">
                      <td colspan="4" class="text-center py-4 text-muted">No completed treatments found.</td>
                    </tr>
                    <tr v-for="record in history" :key="record.id">
                      <td class="fw-bold">{{ record.date }}</td>
                      <td>{{ record.patient_name }}</td>
                      <td>{{ record.diagnosis }}</td>
                      <td>{{ record.prescription }}</td>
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
const message = ref('');
const alertType = ref('info');


const selectedMonth = ref('');
const isExporting = ref(false);


const currentMonthMax = new Date().toISOString().slice(0, 7); 

onMounted(async () => {
  try {
    const res = await api.get('/doctor/my-history');
    history.value = res.data;
  } catch (err) { 
    console.error("Error fetching history", err); 
  }
  

  selectedMonth.value = currentMonthMax;
});

const triggerExport = async () => {
  isExporting.value = true;
  message.value = '';
  
  try {
    const res = await api.post('/doctor/export-history', {
      monthPicker: selectedMonth.value 
    });
    alertType.value = 'success';
    message.value = res.data.msg;
  } catch (err) {
    alertType.value = 'danger';
    message.value = 'Failed to trigger export process.';
  } finally {
    isExporting.value = false;
  }
};
</script>