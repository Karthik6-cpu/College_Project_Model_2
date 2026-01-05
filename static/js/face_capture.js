const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const imageData = document.getElementById("image_data");

const captureBtn = document.getElementById("captureBtn");
const retakeBtn = document.getElementById("retakeBtn");

const afterCapture = document.getElementById("afterCapture");
const successOverlay = document.getElementById("successOverlay");
const placeholder = document.getElementById("placeholder");

// Start camera
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        video.srcObject = stream;

        // ✅ Hide placeholder when video loads
        video.onloadeddata = () => {
            placeholder.style.display = "none";
        };
    })
    .catch(() => alert("Camera access denied"));

captureBtn.onclick = () => {
    const ctx = canvas.getContext("2d");

    const SIZE = 240;
    canvas.width = SIZE;
    canvas.height = SIZE;

    ctx.drawImage(video, 0, 0, SIZE, SIZE);

    // Compress image
    imageData.value = canvas.toDataURL("image/jpeg", 0.4);

    // UI changes
    successOverlay.style.display = "flex";
    captureBtn.style.display = "none";
    afterCapture.style.display = "block";
};

retakeBtn.onclick = () => {
    successOverlay.style.display = "none";
    captureBtn.style.display = "block";
    afterCapture.style.display = "none";
};
