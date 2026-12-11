import axios from 'axios';
import { useAuthStore } from '@/store/auth';


const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});


api.interceptors.request.use(
  (config) => {

    const token = localStorage.getItem('access_token');
    
    if (token) {
 
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


api.interceptors.response.use(
  (response) => {
 
    return response;
  },
  (error) => {
    const auth = useAuthStore();

    if (error.response && [401, 403].includes(error.response.status)) {
      console.warn("Session expired or unauthorized. Logging out...");
      
   
      auth.logout();
      
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    
    return Promise.reject(error);
  }
);

export default api;