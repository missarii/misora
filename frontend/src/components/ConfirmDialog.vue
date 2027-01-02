<template>
  <Transition name="fade">
    <div v-if="modelValue" class="confirm-dialog-overlay" @click.self="close">
      <div class="confirm-dialog" role="dialog" aria-modal="true" aria-labelledby="dialog-title" aria-describedby="dialog-message">
        <div class="dialog-header">
          <h3 id="dialog-title">{{ title }}</h3>
        </div>
        <div class="dialog-body">
          <p id="dialog-message">{{ message }}</p>
          <slot name="extra"></slot>
        </div>
        <div class="dialog-footer">
          <button 
            type="button" 
            class="btn btn-cancel" 
            @click="close"
            :disabled="loading"
          >
            {{ cancelText }}
          </button>
          <button 
            type="button" 
            class="btn btn-confirm" 
            @click="confirm"
            :disabled="loading"
            :class="{ 'loading': loading }"
          >
            <span v-if="loading" class="spinner"></span>
            {{ confirmText }}
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, watch } from 'vue'

defineProps({
  modelValue: Boolean,
  title: {
    type: String,
    default: 'Confirm Action'
  },
  message: {
    type: String,
    default: 'Are you sure you want to proceed?'
  },
  confirmText: {
    type: String,
    default: 'Confirm'
  },
  cancelText: {
    type: String,
    default: 'Cancel'
  },
  variant: {
    type: String,
    default: 'danger'
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])

const close = () => {
  emit('update:modelValue', false)
  emit('cancel')
}

const confirm = () => {
  emit('confirm')
  emit('update:modelValue', false)
}
</script>

<style scoped>
.confirm-dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
  animation: fadeIn 0.15s ease-out;
}

.confirm-dialog {
  background: var(--card-bg, #fff);
  border-radius: 12px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
  width: 100%;
  max-width: 400px;
  animation: slideUp 0.2s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from { 
    opacity: 0;
    transform: translateY(20px);
  }
  to { 
    opacity: 1;
    transform: translateY(0);
  }
}

.dialog-header {
  padding: 1.25rem 1.5rem 0.5rem;
  border-bottom: 1px solid var(--border-color, #eee);
  margin-bottom: 0.5rem;
}

.dialog-header h3 {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--text-primary, #1a1a1a);
}

.dialog-body {
  padding: 0.5rem 1.5rem 1rem;
}

.dialog-body p {
  margin: 0;
  color: var(--text-secondary, #4a4a4a);
  line-height: 1.5;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid var(--border-color, #eee);
}

.btn {
  padding: 0.625rem 1.25rem;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all 0.15s ease;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  min-width: 80px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-cancel {
  background: var(--bg-tertiary, #f3f4f6);
  color: var(--text-primary, #1a1a1a);
}

.btn-cancel:hover:not(:disabled) {
  background: var(--bg-secondary, #e5e7eb);
}

.btn-confirm {
  background: var(--danger-color, #ef4444);
  color: white;
}

.btn-confirm:hover:not(:disabled) {
  background: var(--danger-hover, #dc2626);
}

.btn-confirm.variant-primary {
  background: var(--primary-color, #3b82f6);
}

.btn-confirm.variant-primary:hover:not(:disabled) {
  background: var(--primary-hover, #2563eb);
}

.spinner {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Variant styles */
.confirm-dialog.variant-danger .btn-confirm {
  background: var(--danger-color, #ef4444);
}

.confirm-dialog.variant-primary .btn-confirm {
  background: var(--primary-color, #3b82f6);
}

.confirm-dialog.variant-warning .btn-confirm {
  background: var(--warning-color, #f59e0b);
  color: white;
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .confirm-dialog {
    background: var(--card-bg-dark, #1f2937);
  }
  
  .dialog-header {
    border-color: var(--border-color-dark, #374151);
  }
  
  .dialog-header h3 {
    color: var(--text-primary-dark, #f9fafb);
  }
  
  .dialog-body p {
    color: var(--text-secondary-dark, #d1d5db);
  }
  
  .dialog-footer {
    border-color: var(--border-color-dark, #374151);
  }
  
  .btn-cancel {
    background: var(--bg-tertiary-dark, #374151);
    color: var(--text-primary-dark, #f9fafb);
  }
  
  .btn-cancel:hover:not(:disabled) {
    background: var(--bg-secondary-dark, #4b5563);
  }
}
</style>