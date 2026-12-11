<template>
  <div class="sidebar d-flex flex-column flex-shrink-0 p-3 shadow-lg">
    <div class="text-uppercase text-muted fw-bold small mb-3 px-3 mt-2 letter-spacing">
      {{ role }} Menu
    </div>
    
    <ul class="nav nav-pills flex-column mb-auto gap-1">
      <template v-if="role === 'admin'">
        <li class="nav-item">
          <router-link to="/admin" class="nav-link" active-class="active" exact>
            <i class="bi bi-speedometer2 me-3"></i>Dashboard
          </router-link>
        </li>
        <li>
          <router-link to="/admin/appointments" class="nav-link" active-class="active">
            <i class="bi bi-journal-medical me-3"></i>All Appointments
          </router-link>
        </li>
        <li>
          <router-link to="/admin/doctors" class="nav-link" active-class="active">
            <i class="bi bi-person-badge me-3"></i>Manage Doctors
          </router-link>
        </li>
        <li>
          <router-link to="/admin/patients" class="nav-link" active-class="active">
            <i class="bi bi-people me-3"></i>Manage Patients
          </router-link>
        </li>
      </template>

      <template v-if="role === 'doctor'">
        <li class="nav-item">
          <router-link to="/doctor" class="nav-link" active-class="active" exact>
            <i class="bi bi-calendar-check me-3"></i>My Appointments
          </router-link>
        </li>
        <li>
          <router-link to="/doctor/profile" class="nav-link" active-class="active">
            <i class="bi bi-person-lines-fill me-3"></i>My Profile
          </router-link>
        </li>
        <li>
          <router-link to="/doctor/availability" class="nav-link" active-class="active">
            <i class="bi bi-clock-history me-3"></i>Availability
          </router-link>
        </li>
        <li>
          <router-link to="/doctor/history" class="nav-link" active-class="active">
            <i class="bi bi-folder2-open me-3"></i>Treatment History
          </router-link>
        </li>
      </template>

      <template v-if="role === 'patient'">
        <li class="nav-item">
          <router-link to="/patient" class="nav-link" active-class="active" exact>
            <i class="bi bi-house me-3"></i>Dashboard
          </router-link>
        </li>
        <li>
          <router-link to="/patient/book" class="nav-link" active-class="active">
            <i class="bi bi-search me-3"></i>Find Doctors
          </router-link>
        </li>
        <li>
          <router-link to="/patient/history" class="nav-link" active-class="active">
            <i class="bi bi-file-earmark-medical me-3"></i>Medical History
          </router-link>
        </li>
        <li>
          <router-link to="/patient/profile" class="nav-link" active-class="active">
            <i class="bi bi-person-gear me-3"></i>My Profile
          </router-link>
        </li>
      </template>
    </ul>
    
    <hr class="border-secondary opacity-50" />
    <div class="d-flex align-items-center px-2 text-secondary small fw-bold">
      <i class="bi bi-shield-check me-2 fs-5"></i> HMS System v1.2.0
    </div>
  </div>
</template>

<script setup>
defineProps(['role']);
</script>

<style scoped>
.sidebar {
  min-height: calc(100vh - 66px); 
  background-color: #212529;
  color: white;
}

.letter-spacing {
  letter-spacing: 1px;
}

.nav-link {
  color: #adb5bd;
  border-radius: 8px;
  padding: 12px 16px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.nav-link:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: #ffffff;
  transform: translateX(6px);
}

.nav-link i {
  font-size: 1.15rem;
  transition: all 0.3s ease;
}

.nav-link.active {
  background-color: #0d6efd;
  color: white;
  box-shadow: 0 4px 10px rgba(13, 110, 253, 0.3);
}

.nav-link.active i {
  color: #ffffff;
}
</style>