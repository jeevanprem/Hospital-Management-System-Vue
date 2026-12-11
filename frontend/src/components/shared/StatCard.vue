<template>
  <div class="card stat-card border-0 shadow-sm mb-3" :class="`bg-light text-dark` ">
    <div class="card-body d-flex align-items-center">
      <div class="rounded-circle p-3 me-3" :class="`bg-${color} bg-opacity-10 text-${color}`">
        <i :class="`bi bi-${icon} fs-4` "></i>
      </div>
      <div>
        <h6 class="card-title text-muted mb-0 small uppercase">{{ title }}</h6>
        <h3 class="fw-bold mb-0">{{ value }}</h3>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  title: String,
  value: [String, Number],
  icon: String,
  color: { type: String, default: 'primary' }
});
</script>