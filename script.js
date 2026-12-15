/**
 * DIAGNOSE AI - Global Client Script
 * Manages sidebar responsiveness, toast notifications, modals, and clipboard utilities.
 */

document.addEventListener('DOMContentLoaded', () => {
  // Initialize Lucide icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // Sidebar Mobile Toggle
  const sidebarToggle = document.getElementById('sidebarToggle');
  const appSidebar = document.getElementById('appSidebar');

  if (sidebarToggle && appSidebar) {
    sidebarToggle.addEventListener('click', () => {
      appSidebar.classList.toggle('open');
    });

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 992 && appSidebar.classList.contains('open')) {
        if (!appSidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
          appSidebar.classList.remove('open');
        }
      }
    });
  }

  // Notifications demo button
  const btnNotifications = document.getElementById('btnNotifications');
  if (btnNotifications) {
    btnNotifications.addEventListener('click', () => {
      showToast('All AI threat models and database pipelines are running normally.', 'success');
    });
  }

  // Modal setup
  const modalOverlay = document.getElementById('appModalOverlay');
  const modalCloseBtn = document.getElementById('modalCloseBtn');
  const modalCancelBtn = document.getElementById('modalCancelBtn');

  if (modalOverlay) {
    if (modalCloseBtn) modalCloseBtn.addEventListener('click', hideAppModal);
    if (modalCancelBtn) modalCancelBtn.addEventListener('click', hideAppModal);

    modalOverlay.addEventListener('click', (e) => {
      if (e.target === modalOverlay) {
        hideAppModal();
      }
    });
  }
});

/**
 * Toast Notification System
 * @param {string} message
 * @param {'success'|'error'|'info'} type
 */
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;

  const iconName = type === 'success' ? 'check-circle' : (type === 'error' ? 'alert-octagon' : 'info');
  toast.innerHTML = `
    <i data-lucide="${iconName}" style="width: 18px; height: 18px; flex-shrink: 0;"></i>
    <span style="flex: 1;">${message}</span>
  `;

  container.appendChild(toast);
  if (window.lucide) lucide.createIcons();

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

/**
 * Global Modal Dialog
 */
let currentModalConfirmHandler = null;

function showAppModal(title, bodyHtml, onConfirm = null, confirmText = 'Confirm', showCancel = true) {
  const overlay = document.getElementById('appModalOverlay');
  const titleEl = document.getElementById('modalTitle');
  const bodyEl = document.getElementById('modalBody');
  const confirmBtn = document.getElementById('modalConfirmBtn');
  const cancelBtn = document.getElementById('modalCancelBtn');

  if (!overlay || !titleEl || !bodyEl || !confirmBtn) return;

  titleEl.textContent = title;
  bodyEl.innerHTML = bodyHtml;
  confirmBtn.textContent = confirmText;

  if (cancelBtn) {
    cancelBtn.style.display = showCancel ? 'inline-flex' : 'none';
  }

  if (currentModalConfirmHandler) {
    confirmBtn.removeEventListener('click', currentModalConfirmHandler);
  }

  currentModalConfirmHandler = async () => {
    if (onConfirm) {
      await onConfirm();
    }
    hideAppModal();
  };

  confirmBtn.addEventListener('click', currentModalConfirmHandler);
  overlay.classList.add('active');
  if (window.lucide) lucide.createIcons();
}

function hideAppModal() {
  const overlay = document.getElementById('appModalOverlay');
  if (overlay) {
    overlay.classList.remove('active');
  }
}

/**
 * Clipboard Copy Utility
 * @param {string} text
 */
async function copyTextToClipboard(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
    } else {
      const textArea = document.createElement('textarea');
      textArea.value = text;
      textArea.style.position = 'fixed';
      textArea.style.opacity = '0';
      document.body.appendChild(textArea);
      textArea.focus();
      textArea.select();
      document.execCommand('copy');
      textArea.remove();
    }
    showToast('Copied to clipboard successfully!', 'success');
  } catch (err) {
    showToast('Failed to copy to clipboard.', 'error');
  }
}
