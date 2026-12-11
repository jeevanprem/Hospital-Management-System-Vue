import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../store/auth';

const routes = [
  
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/login', name: 'Login', component: () => import('../views/Auth/Login.vue') },
  { path: '/register', name: 'Register', component: () => import('../views/Auth/Register.vue') },


  {
    path: '/admin',
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      { path: '', name: 'AdminDashboard', component: () => import('../views/Admin/Dashboard.vue') },
      { path: 'doctors', name: 'ManageDoctors', component: () => import('../views/Admin/ManageDoctors.vue') },
      { path: 'patients', name: 'ManagePatients', component: () => import('../views/Admin/ManagePatients.vue') },
      { path: 'search', name: 'UserSearch', component: () => import('../views/Admin/UserSearch.vue') },
      { path: 'appointments', name: 'ManageAppointments', component: () => import('../views/Admin/ManageAppointments.vue') }
    ]
  },


  {
    path: '/doctor',
    meta: { requiresAuth: true, role: 'doctor' },
    children: [
      { path: '', name: 'DoctorDashboard', component: () => import('../views/Doctor/Dashboard.vue') },
      { path: 'availability', name: 'MyAvailability', component: () => import('../views/Doctor/MyAvailability.vue') },
      { path: 'profile', name: 'DoctorProfile', component: () => import('../views/Doctor/Profile.vue') },
      { path: 'history', name: 'DoctorHistory', component: () => import('../views/Doctor/DoctorHistory.vue') },
      
      { path: 'treatment', name: 'PatientHistory', component: () => import('../views/Doctor/TreatmentForm.vue') } 
    ]
  },

  // Patient Routes
  {
    path: '/patient',
    meta: { requiresAuth: true, role: 'patient' },
    children: [
      { path: '', name: 'PatientDashboard', component: () => import('../views/Patient/Dashboard.vue') },
      { path: 'book', name: 'Booking', component: () => import('../views/Patient/Booking.vue') },
      { path: 'history', name: 'TreatmentHistory', component: () => import('../views/Patient/TreatmentHistory.vue') },
      { path: 'profile', name: 'PatientProfile', component: () => import('../views/Patient/Profile.vue') },
    ]
  },

  { path: '/:pathMatch(.*)*', redirect: '/login' }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  const auth = useAuthStore();

  if (to.meta.requiresAuth && !auth.isAuthenticated.value) {
    return next('/login');
  }

  if (to.meta.role && auth.role.value !== to.meta.role) {

    alert("Unauthorized access!");
    return next(`/${auth.role.value}`);
  }

  next();
});

export default router;