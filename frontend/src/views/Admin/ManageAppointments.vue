<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="admin" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">All Hospital Appointments</h2>
          
          <div class="card border-0 shadow-sm">
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Date & Time</th>
                      <th>Patient</th>
                      <th>Doctor</th>
                      <th>Department</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="appointments.length === 0">
                      <td colspan="5" class="text-center py-4 text-muted">No appointments found.</td>
                    </tr>
                    <tr v-for="appt in appointments" :key="appt.id">
                      <td class="fw-bold">{{ appt.date }} <span class="text-muted small">({{ appt.time }})</span></td>
                      <td>{{ appt.patient_name }}</td>
                      <td>Dr. {{ appt.doctor_name }}</td>
                      <td><span class="badge bg-secondary">{{ appt.department }}</span></td>
                      <td>
                        <span class="badge" :class="{
                          'bg-success': appt.status === 'Completed', 
                          'bg-warning text-dark': appt.status === 'Booked',
                          'bg-danger': appt.status === 'Cancelled'
                        }">
                          {{ appt.status }}
                        </span>
                      </td>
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

const appointments = ref([]);

const fetchAppointments = async () => {
  try {
    const res = await api.get('/admin/appointments');
    appointments.value = res.data;
  } catch (err) {
    console.error("Error fetching appointments", err);
  }
};

onMounted(() => fetchAppointments());
</script>