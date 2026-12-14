const memoryDialog = document.querySelector('#memory-dialog');
const saveButton = document.querySelector('.save-button');
let previousFocus;
saveButton.addEventListener('click', () => {
  previousFocus = document.activeElement;
  memoryDialog.showModal();
});
memoryDialog.addEventListener('close', () => {
  previousFocus?.focus();
});
