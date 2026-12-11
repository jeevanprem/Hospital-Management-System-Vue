<template>
  <div>
    <Navbar />
    <div class="container-fluid">
      <div class="row">
        <div class="col-md-3 col-lg-2 d-md-block bg-dark sidebar collapse p-0">
          <Sidebar role="admin" />
        </div>

        <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
          <h2 class="fw-bold mb-4">User Directory & Access Control</h2>
          
          <div class="card border-0 shadow-sm mb-4">
            <div class="card-body">
              <div class="input-group">
                <span class="input-group-text bg-white"><i class="bi bi-search"></i></span>
                <input type="text" class="form-control" placeholder="Search users by name..." v-model="searchQuery" @keyup.enter="searchUsers">
                <button class="btn btn-primary px-4" @click="searchUsers">Search</button>
              </div>
            </div>
          </div>

          <div class="card border-0 shadow-sm">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>User ID</th>
                    <th>Username</th>
                    <th>Role</th>
                    <th>System Access</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>101</td>
                    <td>Saurav_Patient</td>
                    <td><span class="badge bg-secondary">Patient</span></td>
                    <td><span class="badge bg-success">Active</span></td>
                    <td>
                      <button class="btn btn-sm btn-outline-danger fw-bold" @click="toggleStatus(101)">
                        Blacklist User
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import api from '@/services/api';
import Navbar from '@/components/Navbar.vue';
import Sidebar from '@/components/Sidebar.vue';

const searchQuery = ref('');

const searchUsers = () => {

  console.log("Searching for:", searchQuery.value);
};

const toggleStatus = async (userId) => {
  if(confirm("Are you sure you want to change this user's access?")) {
    try {
      await api.patch(`/admin/users/toggle-status/${userId}`);
      alert("User access updated successfully.");
  
    } catch (error) {
      alert("Error updating user status.");
    }
  }
};
</script>