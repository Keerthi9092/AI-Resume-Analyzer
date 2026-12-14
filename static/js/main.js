const fileInput = document.getElementById("resume");
const fileName = document.getElementById("fileName");
const uploadZone = document.querySelector(".upload-zone");
const description = document.getElementById("job_description");
const charCount = document.getElementById("charCount");
const form = document.getElementById("analysisForm");
const submitButton = document.getElementById("submitButton");

if (fileInput && fileName) {
  fileInput.addEventListener("change", () => {
    fileName.textContent = fileInput.files.length ? fileInput.files[0].name : "Choose a PDF or drag it here";
  });
}
if (description && charCount) {
  const updateCount = () => charCount.textContent = `${description.value.length} characters`;
  description.addEventListener("input", updateCount);
  updateCount();
}
if (uploadZone && fileInput) {
  ["dragenter", "dragover"].forEach(eventName => uploadZone.addEventListener(eventName, event => {
    event.preventDefault();
    uploadZone.classList.add("dragover");
  }));
  ["dragleave", "drop"].forEach(eventName => uploadZone.addEventListener(eventName, event => {
    event.preventDefault();
    uploadZone.classList.remove("dragover");
  }));
  uploadZone.addEventListener("drop", event => {
    const files = event.dataTransfer.files;
    if (files.length && files[0].type === "application/pdf") {
      fileInput.files = files;
      fileInput.dispatchEvent(new Event("change"));
    }
  });
}
if (form && submitButton) {
  form.addEventListener("submit", () => {
    submitButton.disabled = true;
    submitButton.querySelector("span:first-child").textContent = "Analyzing...";
  });
}
