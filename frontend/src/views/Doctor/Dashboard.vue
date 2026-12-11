
<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="doctor" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-4 border-bottom">
            <h1 class="h2 fw-bold">Doctor Dashboard</h1>
          </div>

          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm mb-4">
            <div class="card-header bg-white py-3">
              <h5 class="mb-0 fw-bold"><i class="bi bi-calendar-event me-2"></i>Assigned Appointments</h5>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Patient Name</th>
                      <th>Date & Time</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="isLoading">
                      <td colspan="4" class="text-center py-4">
                        <div class="spinner-border text-primary" role="status"></div>
                      </td>
                    </tr>
                    <tr v-else-if="appointments.length === 0">
                      <td colspan="4" class="text-center py-4 text-muted">No appointments assigned yet.</td>
                    </tr>
                    <tr v-for="appt in appointments" :key="appt.id">
                      <td class="fw-bold">{{ appt.patient }}</td>
                      <td>{{ appt.date }} <span class="text-muted small">({{ appt.time || 'TBD' }})</span></td>
                      <td>
                        <span class="badge" :class="appt.status === 'Completed' ? 'bg-success' : 'bg-warning text-dark'">
                          {{ appt.status }}
                        </span>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-info me-1 fw-bold" @click="viewHistory(appt.patient_id, appt.patient)" title="View Past Records">
                          <i class="bi bi-journal-medical"></i>
                        </button>
                        
                        <template v-if="appt.status === 'Booked'">
                          <button class="btn btn-sm btn-primary fw-bold me-1" @click="provideTreatment(appt.id, appt.patient)">
                            <i class="bi bi-pencil-square"></i> Update
                          </button>
                          <button class="btn btn-sm btn-outline-danger fw-bold" @click="cancelAppointment(appt.id)">
                            Cancel
                          </button>
                        </template>
                        <button v-else class="btn btn-sm btn-outline-secondary" disabled>
                          <i class="bi bi-check2-circle"></i> Done
                        </button>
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
                    <i class="bi bi-journal-text text-primary me-2"></i> Patient Records: {{ selectedPatientName }}
                  </h5>
                  <button type="button" class="btn-close" @click="closeModal"></button>
                </div>
                <div class="modal-body p-4">
                  <div v-if="isLoadingHistory" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status"></div>
                  </div>
                  <div v-else-if="patientHistory.length === 0" class="text-center py-4 text-muted">
                    This patient has no previous completed records.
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
import { useRouter } from 'vue-router';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const router = useRouter();
const appointments = ref([]);
const isLoading = ref(true);
const message = ref('');
const alertType = ref('info');

// Modal State
const showModal = ref(false);
const patientHistory = ref([]);
const selectedPatientName = ref('');
const isLoadingHistory = ref(false);

const fetchAppointments = async () => {
  try {
    const response = await api.get('/doctor/my-appointments');
    appointments.value = response.data;
  } catch (error) {
    message.value = 'Failed to load appointments.';
    alertType.value = 'danger';
  } finally {
    isLoading.value = false;
  }
};

const provideTreatment = (apptId, patientName) => {
  router.push({ name: 'PatientHistory', query: { apptId, patientName } });
};

const viewHistory = async (patientId, patientName) => {
  showModal.value = true;
  isLoadingHistory.value = true;
  selectedPatientName.value = patientName;
  patientHistory.value = [];
  
  try {
    const res = await api.get(`/doctor/patients/${patientId}/history`);
    patientHistory.value = res.data;
  } catch (err) {
    message.value = 'Failed to load history'; alertType.value = 'danger';
  } finally {
    isLoadingHistory.value = false;
  }
};
const cancelAppointment = async (id) => {
  if (confirm("Are you sure you want to cancel this appointment? The slot will become available again.")) {
    try {
     
      await api.patch(`/doctor/cancel-appointment/${id}`);
      message.value = 'Appointment cancelled successfully.';
      alertType.value = 'success';
      fetchAppointments(); 
    } catch (error) {
      message.value = 'Failed to cancel appointment.';
      alertType.value = 'danger';
    }
  }
};

const closeModal = () => {
  showModal.value = false;
};

onMounted(() => {
  fetchAppointments();
});
</script>