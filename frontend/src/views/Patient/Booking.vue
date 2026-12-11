<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="patient" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Find a Doctor & Book</h2>
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="card border-0 shadow-sm mb-4">
            <div class="card-body">
              <div class="input-group input-group-lg">
                <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
                <input 
                  type="text" 
                  class="form-control border-start-0 ps-0" 
                  placeholder="Search by doctor name or specialization..." 
                  v-model="searchQuery"
                  @keyup.enter="searchDoctors"
                >
                <button class="btn btn-primary px-4 fw-bold" @click="searchDoctors">Search</button>
              </div>
            </div>
          </div>

          <div class="row">
            <div class="col-lg-5 mb-4" style="max-height: 80vh; overflow-y: auto;">
              <h5 class="fw-bold mb-3 text-muted">Available Doctors by Department</h5>
              
              <div v-if="doctors.length === 0" class="text-center text-muted py-4 card border-0 shadow-sm">
                No doctors found.
              </div>

              <div v-for="(docs, deptName) in groupedDoctors" :key="deptName" class="mb-4">
                <h6 class="fw-bold text-primary border-bottom pb-2 mb-3">
                  <i class="bi bi-diagram-3 me-2"></i>{{ deptName }} Department
                </h6>
                
                <div class="row g-3">
                  <div class="col-12" v-for="doc in docs" :key="doc.id">
                    <div 
                      class="card border-0 shadow-sm h-100 transition-hover"
                      @click="selectDoctor(doc)"
                      :class="{'border-primary border-2 bg-light': selectedDoctor?.id === doc.id}"
                      style="cursor: pointer;"
                    >
                      <div class="card-body p-3">
                        <div class="d-flex align-items-center">
                          <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center me-3" style="width: 50px; height: 50px; font-size: 1.5rem;">
                            <i class="bi bi-person"></i>
                          </div>
                          <div>
                            <h6 class="mb-1 fw-bold">Dr. {{ doc.name }}</h6>
                            <div class="text-muted small mb-1">{{ doc.spec }}</div>
                            <span class="badge bg-success-subtle text-success border border-success-subtle">
                              {{ doc.experience || 0 }} Years Exp.
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="col-lg-7 mb-4" v-if="selectedDoctor">
              <div class="card border-0 shadow-sm h-100 border-top border-primary border-4">
                <div class="card-body p-4">
                  <h5 class="fw-bold mb-1">Book Appointment with Dr. {{ selectedDoctor.name }}</h5>
                  <p class="text-muted border-bottom pb-3">Click on any green slot to instantly book your appointment.</p>

                  <div class="d-flex mb-3 text-muted small fw-bold">
                    <div class="me-4"><i class="bi bi-square border border-success text-success me-1 px-2 py-1"></i> Available</div>
                    <div><i class="bi bi-square border border-danger text-danger me-1 px-2 py-1"></i> Booked</div>
                  </div>

                  <div v-if="isLoadingSchedule" class="text-center py-5">
                    <div class="spinner-border text-primary" role="status"></div>
                  </div>

                  <div v-else class="schedule-grid">
                    <div v-for="(day, index) in schedule" :key="index" class="row align-items-center mb-3">
                      <div class="col-md-4 col-xl-3 mb-2 mb-md-0">
                        <div class="p-2 border bg-light text-center fw-bold rounded">
                          {{ day.displayDate }}
                        </div>
                      </div>

                      <div class="col-md-4 col-xl-4 mb-2 mb-md-0">
                        <button 
                          class="btn w-100 fw-bold border-2"
                          :class="day.morning.isBooked ? 'btn-outline-danger' : 'btn-outline-success'"
                          :disabled="day.morning.isBooked || isSubmitting"
                          @click="confirmBooking(day.date, '08:00', day.displayDate, 'Morning')"
                        >
                          <span v-if="day.morning.isBooked">08:00 AM - Booked</span>
                          <span v-else>08:00 AM - Available</span>
                        </button>
                      </div>

                      <div class="col-md-4 col-xl-4">
                        <button 
                          class="btn w-100 fw-bold border-2"
                          :class="day.evening.isBooked ? 'btn-outline-danger' : 'btn-outline-success'"
                          :disabled="day.evening.isBooked || isSubmitting"
                          @click="confirmBooking(day.date, '13:00', day.displayDate, 'Evening')"
                        >
                          <span v-if="day.evening.isBooked">01:00 PM - Booked</span>
                          <span v-else>01:00 PM - Available</span>
                        </button>
                      </div>
                    </div>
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
import { ref, onMounted, computed } from 'vue';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const searchQuery = ref('');
const doctors = ref([]);
const selectedDoctor = ref(null);

const schedule = ref([]);
const isLoadingSchedule = ref(false);
const isSubmitting = ref(false);
const message = ref('');
const alertType = ref('info');


const groupedDoctors = computed(() => {
  return doctors.value.reduce((acc, doc) => {
    
    const dept = doc.dept || 'General';
    if (!acc[dept]) {
      acc[dept] = [];
    }
    acc[dept].push(doc);
    return acc;
  }, {});
});


const searchDoctors = async () => {
  try {
    const response = await api.get(`/patient/search-doctors?q=${searchQuery.value}`);
    doctors.value = response.data;
  } catch (error) {
    message.value = 'Error fetching doctors.'; alertType.value = 'danger';
  }
};

const selectDoctor = (doc) => {
  selectedDoctor.value = doc;
  message.value = '';
  fetchDoctorSchedule(doc.id);
};

const fetchDoctorSchedule = async (docId) => {
  isLoadingSchedule.value = true;
  try {
    const response = await api.get(`/patient/doctor-schedule/${docId}`);
    const bookedSlots = response.data; 

    const next7Days = [];
    const today = new Date();

    for (let i = 0; i < 7; i++) {
      const currentDate = new Date(today);
      currentDate.setDate(today.getDate() + i);
      
      const dateString = currentDate.toISOString().split('T')[0];
      const displayDate = currentDate.toLocaleDateString('en-GB'); 

      // Check if slots are taken
      const isMorningBooked = bookedSlots.some(a => a.date === dateString && a.time.startsWith('08:00'));
      const isEveningBooked = bookedSlots.some(a => a.date === dateString && a.time.startsWith('13:00'));

      next7Days.push({
        date: dateString, displayDate: displayDate,
        morning: { isBooked: isMorningBooked },
        evening: { isBooked: isEveningBooked }
      });
    }
    schedule.value = next7Days;
  } catch (error) {
    message.value = "Failed to load doctor's schedule."; alertType.value = "danger";
  } finally {
    isLoadingSchedule.value = false;
  }
};

const confirmBooking = async (date, time, displayDate, timeLabel) => {
  if (confirm(`Confirm booking with Dr. ${selectedDoctor.value.name} on ${displayDate} (${timeLabel} Slot)?`)) {
    isSubmitting.value = true;
    message.value = '';

    try {
      await api.post('/patient/book', {
        doctor_id: selectedDoctor.value.id,
        date: date,
        time: time
      });
      alertType.value = 'success';
      message.value = 'Appointment booked successfully!';
      
   
      fetchDoctorSchedule(selectedDoctor.value.id); 
    } catch (error) {
      alertType.value = 'danger';
      message.value = error.response?.data?.msg || 'Failed to book appointment.';
    } finally {
      isSubmitting.value = false;
    }
  }
};

onMounted(() => {
  searchDoctors(); 
});
</script>

<style scoped>
.transition-hover {
  transition: all 0.2s ease-in-out;
}
.transition-hover:hover {
  transform: translateY(-2px);
  box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15) !important;
}
</style>