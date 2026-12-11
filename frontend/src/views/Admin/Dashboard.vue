<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="admin" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
            <h1 class="h2 fw-bold">Welcome, Admin</h1>
          </div>

          <div class="row mb-4">
            <div class="col-md-4">
              <StatCard title="Total Doctors" :value="stats.doctors" icon="person-badge" color="primary" />
            </div>
            <div class="col-md-4">
              <StatCard title="Total Patients" :value="stats.patients" icon="people" color="success" />
            </div>
            <div class="col-md-4">
              <StatCard title="Total Appointments" :value="stats.appointments" icon="calendar-check" color="warning" />
            </div>
          </div>

          <div class="card border-0 shadow-sm">
            <div class="card-header bg-white py-3">
              <h5 class="mb-0 fw-bold">Upcoming Appointments</h5>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th>Sr No.</th>
                      <th>Patient Name</th>
                      <th>Doctor Name</th>
                      <th>Department</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="appointments.length === 0">
                      <td colspan="5" class="text-center py-4 text-muted">No upcoming appointments found.</td>
                    </tr>
                    <tr v-for="(appt, index) in appointments" :key="appt.id">
                      <td>{{ index + 1 }}</td>
                      <td>{{ appt.patient_name }}</td>
                      <td>Dr. {{ appt.doctor_name }}</td>
                      <td><span class="badge bg-info text-dark">{{ appt.department }}</span></td>
                      <td>
                        <span class="badge" :class="{'bg-success': appt.status === 'Completed', 'bg-warning text-dark': appt.status === 'Booked'}">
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
import StatCard from '@/components/shared/StatCard.vue';

const stats = ref({ doctors: 0, patients: 0, appointments: 0 });
const appointments = ref([]); 

const fetchDashboardData = async () => {
  try {
    const statRes = await api.get('/admin/stats');
    stats.value = statRes.data;
    
    // Fetch all appts and filter for only the active "Booked" ones for the dashboard
    const apptRes = await api.get('/admin/appointments');
    appointments.value = apptRes.data.filter(a => a.status === 'Booked');
  } catch (error) {
    console.error("Failed to load dashboard data", error);
  }
};

onMounted(() => {
  fetchDashboardData();
});
</script>