<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="doctor" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Doctor's Availability</h2>
          
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm" style="max-width: 800px;">
            <div class="card-body p-4">
              <div class="d-flex mb-4 text-muted small fw-bold">
                <div class="me-4"><i class="bi bi-square border border-success text-success me-1 px-2 py-1"></i> Available</div>
                <div><i class="bi bi-square border border-danger text-danger me-1 px-2 py-1"></i> Booked / Blocked</div>
              </div>

              <div v-if="isLoading" class="text-center py-5">
                <div class="spinner-border text-primary" role="status"></div>
              </div>
              
              <div v-else class="schedule-grid">
                <div v-for="(day, index) in schedule" :key="index" class="row align-items-center mb-3">
                  <div class="col-md-4 mb-2 mb-md-0">
                    <div class="p-2 border bg-light text-center fw-bold rounded">
                      {{ day.displayDate }}
                    </div>
                  </div>

                  <div class="col-md-4 mb-2 mb-md-0">
                    <button 
                      class="btn w-100 fw-bold border-2"
                      :class="day.morning.isBooked ? 'btn-outline-danger' : 'btn-outline-success'"
                      disabled
                    >
                      08:00 AM - 11:00 AM
                    </button>
                  </div>

                  <div class="col-md-4">
                    <button 
                      class="btn w-100 fw-bold border-2"
                      :class="day.evening.isBooked ? 'btn-outline-danger' : 'btn-outline-success'"
                      disabled
                    >
                      01:00 PM - 04:00 PM
                    </button>
                  </div>
                </div>
              </div>
              
              <div class="mt-4 text-center text-muted small">
                Time schedule operates on fixed time slots for morning and evening.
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

const schedule = ref([]);
const isLoading = ref(true);
const message = ref('');
const alertType = ref('info');

const generateSchedule = async () => {
  isLoading.value = true;
  try {
    
    const response = await api.get('/doctor/my-appointments');
    const appointments = response.data.filter(a => a.status === 'Booked');

    const next7Days = [];
    const today = new Date();

    for (let i = 0; i < 7; i++) {
      const currentDate = new Date(today);
      currentDate.setDate(today.getDate() + i);
      
      const dateString = currentDate.toISOString().split('T')[0];
      
      const displayDate = currentDate.toLocaleDateString('en-GB');

      
      const isMorningBooked = appointments.some(a => a.date === dateString && a.time.startsWith('08:00'));
   
      const isEveningBooked = appointments.some(a => a.date === dateString && a.time.startsWith('13:00'));

      next7Days.push({
        date: dateString,
        displayDate: displayDate,
        morning: { isBooked: isMorningBooked },
        evening: { isBooked: isEveningBooked }
      });
    }

    schedule.value = next7Days;
  } catch (error) {
    message.value = "Failed to load schedule data.";
    alertType.value = "danger";
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  generateSchedule();
});
</script>