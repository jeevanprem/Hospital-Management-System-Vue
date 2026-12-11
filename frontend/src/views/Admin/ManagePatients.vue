
<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="admin" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Manage Patients</h2>
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm mb-4">
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Patient Info</th>
                      <th>Contact</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="patients.length === 0"><td colspan="4" class="text-center py-4 text-muted">No patients registered.</td></tr>
                    <tr v-for="pat in patients" :key="pat.id">
                      <td class="fw-bold">{{ pat.username }}<br><small class="text-muted fw-normal">ID: {{ pat.id }}</small></td>
                      <td>{{ pat.contact || 'N/A' }}</td>
                      <td>
                        <span :class="['badge', pat.is_active ? 'bg-success' : 'bg-danger']">
                          {{ pat.is_active ? 'Active' : 'Blacklisted' }}
                        </span>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-info me-1" @click="viewHistory(pat)" title="View Medical History">
                          <i class="bi bi-journal-medical"></i> History
                        </button>
                        <button class="btn btn-sm btn-outline-warning me-1" @click="toggleStatus(pat.id)" title="Toggle Blacklist">
                          <i class="bi bi-slash-circle"></i> Toggle Access
                        </button>
                        <button class="btn btn-sm btn-outline-danger" @click="deletePatient(pat.id)" title="Delete"><i class="bi bi-trash"></i></button>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div v-if="showModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.6);" tabindex="-1">
            <div class="modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable">
              <div class="modal-content border-0 shadow-lg">
                <div class="modal-header bg-light">
                  <h5 class="modal-title fw-bold">
                    <i class="bi bi-journal-text text-primary me-2"></i> Medical History: {{ selectedPatientName }}
                  </h5>
                  <button type="button" class="btn-close" @click="closeModal"></button>
                </div>
                <div class="modal-body p-4">
                  <div v-if="isLoadingHistory" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status"></div>
                  </div>
                  <div v-else-if="patientHistory.length === 0" class="text-center py-4 text-muted">
                    This patient has no completed medical records.
                  </div>
                  <div v-else>
                    <div v-for="record in patientHistory" :key="record.id" class="card border-0 shadow-sm mb-3 bg-light">
                      <div class="card-body">
                        <div class="d-flex justify-content-between border-bottom pb-2 mb-2">
                          <span class="fw-bold text-primary">{{ record.date }}</span>
                          <span class="text-muted"><i class="bi bi-person-badge me-1"></i>Dr. {{ record.doctor_name }}</span>
                        </div>
                        <p class="mb-1"><strong>Diagnosis:</strong> {{ record.diagnosis }}</p>
                        <p class="mb-0"><strong>Prescription:</strong> {{ record.prescription }}</p>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="modal-footer border-0">
                  <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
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

const patients = ref([]);
const message = ref('');
const alertType = ref('info');

// Modal State
const showModal = ref(false);
const patientHistory = ref([]);
const selectedPatientName = ref('');
const isLoadingHistory = ref(false);

const fetchPatients = async () => {
  try {
    const res = await api.get('/admin/patients');
    patients.value = res.data;
  } catch (err) { console.error(err); }
};

const deletePatient = async (id) => {
  if (confirm("Permanently delete this patient? This will also delete their appointments!")) {
    await api.delete(`/admin/patients/${id}`);
    fetchPatients();
  }
};

const toggleStatus = async (id) => {
  await api.patch(`/admin/users/toggle-status/${id}`);
  fetchPatients();
};

const viewHistory = async (patient) => {
  showModal.value = true;
  isLoadingHistory.value = true;
  selectedPatientName.value = patient.username;
  patientHistory.value = [];
  
  try {
    const res = await api.get(`/admin/patients/${patient.id}/history`);
    patientHistory.value = res.data;
  } catch (err) {
    message.value = 'Failed to load history'; alertType.value = 'danger';
  } finally {
    isLoadingHistory.value = false;
  }
};

const closeModal = () => {
  showModal.value = false;
};

onMounted(() => fetchPatients());
</script>

