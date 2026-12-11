<template>
  <div v-if="message" :class="`alert alert-${type} alert-dismissible fade show`" role="alert">
    <i :class="`bi bi-${icon} me-2` "></i>
    {{ message }}
    <button type="button" class="btn-close" @click="$emit('close')"></button>
  </div>
</template>

<script setup>
import { computed } from 'vue';
const props = defineProps({
  message: String,
  type: { type: String, default: 'info' } 
});

const icon = computed(() => {
  if (props.type === 'success') return 'check-circle';
  if (props.type === 'danger') return 'exclamation-triangle';
  return 'info-circle';
});
</script>