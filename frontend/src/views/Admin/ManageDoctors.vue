<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="admin" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">Manage Doctors</h2>
          <Alert v-if="message" :type="alertType" :message="message" @close="message = ''" />

          <div class="row">
            <div class="col-lg-4 mb-4">
              <div class="card border-0 shadow-sm">
                <div class="card-header bg-white py-3">
                  <h5 class="mb-0 fw-bold">{{ isEditing ? 'Edit Doctor' : 'Add a new Doctor' }}</h5>
                </div>
                <div class="card-body">
                  <form @submit.prevent="isEditing ? updateDoctor() : addDoctor()">
                    <div class="mb-3">
                      <label class="form-label">Username</label>
                      <input type="text" class="form-control" v-model="form.username" required />
                    </div>
                    <div class="mb-3" v-if="!isEditing">
                      <label class="form-label">Password</label>
                      <input type="password" class="form-control" v-model="form.password" required />
                    </div>
                    <div class="mb-3">
                      <label class="form-label">Department</label>
                      <select class="form-select" v-model="form.department_id" required>
                        <option value="" disabled>Select Department</option>
                        <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                          {{ dept.name }}
                        </option>
                      </select>
                    </div>
                    <div class="mb-4">
                      <label class="form-label">Specialization</label>
                      <input type="text" class="form-control" v-model="form.specialization" required />
                    </div>
                    
                    <button type="submit" class="btn btn-success w-100 fw-bold mb-2">
                      {{ isEditing ? 'Save Changes' : 'Add Doctor' }}
                    </button>
                    <button v-if="isEditing" type="button" class="btn btn-secondary w-100" @click="cancelEdit">Cancel</button>
                  </form>
                </div>
              </div>
            </div>

            <div class="col-lg-8">
              <div class="card border-0 shadow-sm">
                <div class="card-body p-0">
                  <div class="table-responsive">
                    <table class="table table-hover align-middle mb-0">
                      <thead class="table-light">
                        <tr>
                          <th>Dr. Name</th>
                          <th>Department</th>
                          <th>Status</th>
                          <th>Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="doc in doctors" :key="doc.id">
                          <td class="fw-bold">{{ doc.username }}<br><small class="text-muted">{{ doc.specialization }}</small></td>
                          <td>{{ doc.department_name }}</td>
                          <td>
                            <span :class="['badge', doc.is_active ? 'bg-success' : 'bg-danger']">
                              {{ doc.is_active ? 'Active' : 'Blacklisted' }}
                            </span>
                          </td>
                          <td>
                            <button class="btn btn-sm btn-outline-primary me-1" @click="startEdit(doc)"><i class="bi bi-pencil"></i></button>
                            <button class="btn btn-sm btn-outline-warning me-1" @click="toggleStatus(doc.id)" title="Toggle Blacklist">
                              <i class="bi bi-slash-circle"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger" @click="deleteDoctor(doc.id)"><i class="bi bi-trash"></i></button>
                          </td>
                        </tr>
                      </tbody>
                    </table>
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
import { ref, reactive, onMounted } from 'vue';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';
import Alert from '@/components/shared/Alert.vue';

const form = reactive({ id: null, username: '', password: '', department_id: '', specialization: '' });
const isEditing = ref(false);
const doctors = ref([]);
const departments = ref([]);
const message = ref('');
const alertType = ref('info');

const fetchData = async () => {
  const deptRes = await api.get('/admin/departments');
  departments.value = deptRes.data;
  const docRes = await api.get('/admin/doctors');
  doctors.value = docRes.data;
};

const addDoctor = async () => {
  try {
    await api.post('/admin/doctors', form);
    showAlert('Doctor added successfully!', 'success');
    cancelEdit();
    fetchData();
  } catch (err) { showAlert(err.response?.data?.msg || 'Error', 'danger'); }
};

const startEdit = (doc) => {
  isEditing.value = true;
  form.id = doc.id; form.username = doc.username; 
  form.department_id = doc.department_id; form.specialization = doc.specialization;
};

const updateDoctor = async () => {
  try {
    await api.put(`/admin/doctors/${form.id}`, form);
    showAlert('Doctor updated successfully!', 'success');
    cancelEdit();
    fetchData();
  } catch (err) { showAlert('Error updating', 'danger'); }
};

const cancelEdit = () => {
  isEditing.value = false;
  form.id = null; form.username = ''; form.password = ''; form.department_id = ''; form.specialization = '';
};

const deleteDoctor = async (id) => {
  if (confirm("Permanently delete this doctor?")) {
    await api.delete(`/admin/doctors/${id}`);
    fetchData();
  }
};

const toggleStatus = async (id) => {
  await api.patch(`/admin/users/toggle-status/${id}`);
  fetchData();
};

const showAlert = (msg, type) => { message.value = msg; alertType.value = type; };
onMounted(() => fetchData());
</script>