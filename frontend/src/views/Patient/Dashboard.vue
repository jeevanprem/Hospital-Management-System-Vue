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
            <h1 class="h2 fw-bold">My Dashboard</h1>
            <button class="btn btn-primary fw-bold" @click="$router.push('/patient/book')">
              <i class="bi bi-plus-circle me-2"></i>Book New Appointment
            </button>
          </div>

          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm mb-4">
            <div class="card-header bg-white py-3">
              <h5 class="mb-0 fw-bold"><i class="bi bi-calendar-event me-2"></i>Upcoming Appointments</h5>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Date & Time</th>
                      <th>Doctor</th>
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
                      <td colspan="4" class="text-center py-4 text-muted">You have no upcoming appointments.</td>
                    </tr>
                    <tr v-for="appt in appointments" :key="appt.id">
                      <td class="fw-bold">{{ appt.date }} <span class="text-muted small">({{ appt.time }})</span></td>
                      <td>Dr. {{ appt.doctor_name }}</td>
                      <td>
                        <span class="badge bg-warning text-dark">{{ appt.status }}</span>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-danger fw-bold" @click="cancelAppointment(appt.id)">
                          Cancel
                        </button>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          
          <div class="row">
            <div class="col-md-6 mb-4">
              <div class="card border-0 shadow-sm h-100 bg-light">
                <div class="card-body text-center py-5">
                  <i class="bi bi-file-earmark-medical text-primary" style="font-size: 3rem;"></i>
                  <h5 class="fw-bold mt-3">Medical History</h5>
                  <p class="text-muted">View your past diagnoses and prescriptions.</p>
                  <router-link to="/patient/history" class="btn btn-outline-primary mt-2">View History</router-link>
                </div>
              </div>
            </div>
            <div class="col-md-6 mb-4">
              <div class="card border-0 shadow-sm h-100 bg-light">
                <div class="card-body text-center py-5">
                  <i class="bi bi-search text-success" style="font-size: 3rem;"></i>
                  <h5 class="fw-bold mt-3">Find Specialists</h5>
                  <p class="text-muted">Search doctors by name or department.</p>
                  <router-link to="/patient/book" class="btn btn-outline-success mt-2">Search Doctors</router-link>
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

const appointments = ref([]);
const isLoading = ref(true);
const message = ref('');
const alertType = ref('info');

const fetchAppointments = async () => {
  try {
    
    const response = await api.get('/patient/appointments');
    appointments.value = response.data.filter(a => a.status === 'Booked');
  } catch (error) {
    console.error("Could not fetch appointments", error);
  } finally {
    isLoading.value = false;
  }
};

const cancelAppointment = async (id) => {
  if (confirm("Are you sure you want to cancel this appointment?")) {
    try {
     
      await api.patch(`/patient/cancel-appointment/${id}`);
      message.value = 'Appointment cancelled successfully.';
      alertType.value = 'success';
      fetchAppointments();
    } catch (error) {
      message.value = 'Failed to cancel appointment.';
      alertType.value = 'danger';
    }
  }
};

onMounted(() => {
  fetchAppointments();
});
</script>