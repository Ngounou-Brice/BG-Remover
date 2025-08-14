const imageInput = document.getElementById("imageInput");
const preview = document.getElementById("preview");
const removeBtn = document.getElementById("removeBtn");
const downloadBtn = document.getElementById("downloadBtn");
const status = document.getElementById("status");
const fileNameInput = document.getElementById("fileName");
const fileTypeSelect = document.getElementById("fileType");

let currentBlob = null;

// Show image preview
imageInput.addEventListener("change", () => {
  const file = imageInput.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = (e) => {
    preview.src = e.target.result;
    preview.classList.remove("hidden");
    downloadBtn.classList.add("hidden");
    currentBlob = null;
    status.textContent = "";
  };
  reader.readAsDataURL(file);
});

// Remove background using remove.bg API
removeBtn.addEventListener("click", async () => {
  const file = imageInput.files[0];
  if (!file) {
    alert("Please upload an image first!");
    return;
  }

  const fileName = fileNameInput.value.trim() || "no-background";
  const fileType = fileTypeSelect.value;

  status.innerHTML = `<span class="spinner"></span> Processing...`;
  removeBtn.disabled = true;

  const formData = new FormData();
  formData.append("image_file", file);
  formData.append("size", "auto");

  try {
    const response = await fetch("https://api.remove.bg/v1.0/removebg", {
      method: "POST",
      headers: {
        "X-Api-Key": "tDZ2DermkJZnaxQp7xryw959" // Replace with your remove.bg API key
      },
      body: formData
    });

    if (!response.ok) throw new Error("Background removal failed.");

    const blob = await response.blob();
    currentBlob = blob;

    const url = URL.createObjectURL(blob);
    preview.src = url;

    downloadBtn.href = url;
    downloadBtn.download = `${fileName}.${fileType}`;
    downloadBtn.classList.remove("hidden");

    status.textContent = "Background removed successfully!";
  } catch (error) {
    status.textContent = `Error: ${error.message}`;
  } finally {
    removeBtn.disabled = false;
  }
});

// Change download type dynamically
fileTypeSelect.addEventListener("change", () => {
  if (!currentBlob) return;

  const fileName = fileNameInput.value.trim() || "no-background";
  const fileType = fileTypeSelect.value;

  if (fileType === "jpg") {
    const canvas = document.createElement("canvas");
    const img = new Image();
    img.onload = () => {
      canvas.width = img.width;
      canvas.height = img.height;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(img, 0, 0);
      canvas.toBlob((blob) => {
        const url = URL.createObjectURL(blob);
        downloadBtn.href = url;
        downloadBtn.download = `${fileName}.jpg`;
      }, "image/jpeg");
    };
    img.src = URL.createObjectURL(currentBlob);
  } else {
    downloadBtn.download = `${fileName}.png`;
  }
});
