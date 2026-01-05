const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const imageData = document.getElementById("image_data");
const form = document.getElementById("verifyForm");

// Start camera
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => video.srcObject = stream)
    .catch(() => alert("Camera access denied"));

function verifyFace() {
    const ctx = canvas.getContext("2d");

    const SIZE = 240;
    canvas.width = SIZE;
    canvas.height = SIZE;

    ctx.drawImage(video, 0, 0, SIZE, SIZE);

    // Capture + compress
    imageData.value = canvas.toDataURL("image/jpeg", 0.4);

    // 🔥 Directly submit form
    form.submit();
}
