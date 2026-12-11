import { reactive, computed } from 'vue';


const state = reactive({
  token: localStorage.getItem('access_token') || null,
  user: JSON.parse(localStorage.getItem('user_info')) || null,
});

export const useAuthStore = () => {
  const token = computed(() => state.token);
  const user = computed(() => state.user);
  const isAuthenticated = computed(() => !!state.token);
  const role = computed(() => state.user?.role || null);

  const setLogin = (token, userInfo) => {
    state.token = token;
    state.user = userInfo;
    localStorage.setItem('access_token', token);
    localStorage.setItem('user_info', JSON.stringify(userInfo));
  };

  const logout = () => {
    state.token = null;
    state.user = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_info');
  };

  return {
    token,
    user,
    isAuthenticated,
    role,
    setLogin,
    logout
  };
};

export default { useAuthStore };