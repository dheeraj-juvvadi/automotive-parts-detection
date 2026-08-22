(() => {
  "use strict";
  const elements = { health: document.getElementById("health"), file: document.getElementById("file"), dropzone: document.getElementById("dropzone"), preview: document.getElementById("preview"), camera: document.getElementById("camera"), browse: document.getElementById("browse"), cameraBtn: document.getElementById("camera-btn"), capture: document.getElementById("capture"), reset: document.getElementById("reset"), analyze: document.getElementById("analyze"), progress: document.getElementById("progress"), progressBar: document.getElementById("progress-bar"), message: document.getElementById("message"), results: document.getElementById("results"), mode: document.getElementById("mode"), languageForm: document.getElementById("language-form"), query: document.getElementById("query") };
  let selectedFile = null;
  let cameraStream = null;
  let requestToken = 0;
  const setBusy = (busy, label = "Running inspection") => {
    elements.analyze.disabled = busy || !selectedFile;
    elements.analyze.classList.toggle("loading", busy);
    elements.analyze.firstElementChild.textContent = busy ? label : "Run inspection";
    [elements.browse, elements.cameraBtn, elements.capture, elements.reset].forEach(control => { control.disabled = busy; });
  };
  const say = (text, state = "") => { elements.message.textContent = text; elements.message.className = `message ${state}`; };
  const clearSelection = () => {
    if (selectedFile instanceof File && selectedFile.__objectUrl) URL.revokeObjectURL(selectedFile.__objectUrl);
    selectedFile = null; elements.preview.hidden = true; elements.preview.removeAttribute("src");
    elements.analyze.disabled = true; elements.reset.disabled = false;
    elements.progress.hidden = true; elements.progressBar.style.width = "0%";
    say("Capture cleared.");
  };
  const setFile = (file) => {
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) return say("Unsupported format. Use JPEG, PNG, or WebP.", "error");
    if (file.size > 12 * 1024 * 1024) return say("File exceeds the 12 MB limit.", "error");
    if (selectedFile instanceof File && selectedFile.__objectUrl) URL.revokeObjectURL(selectedFile.__objectUrl);
    selectedFile = file; selectedFile.__objectUrl = URL.createObjectURL(file);
    elements.preview.src = selectedFile.__objectUrl; elements.preview.hidden = false;
    elements.analyze.disabled = false; elements.reset.disabled = false;
    say(`${file.name} ready · ${(file.size / 1048576).toFixed(2)} MB.`, "ok");
  };
  const stopCamera = () => { if (cameraStream) { cameraStream.getTracks().forEach(track => track.stop()); cameraStream = null; } };
  const renderResult = (payload) => {
    elements.mode.textContent = payload.summary.inference_source === "trained-model" ? "model" : "fallback";
    elements.results.replaceChildren(...payload.detections.map((item, index) => {
      const article = document.createElement("article");
      article.className = "result";
      article.style.animationDelay = `${index * 90}ms`;
      article.innerHTML = `<div class="result-top"><div><span class="rank">${String(item.rank).padStart(2, "0")} / ${item.part.replaceAll("_", " ")}</span><h3>${item.part.replaceAll("_", " ")}</h3></div><strong>${(item.confidence * 100).toFixed(1)}%</strong></div><div class="meter"><span style="--width:${item.confidence * 100}%"></span></div><p>${item.guidance}</p><ul class="checklist">${item.checklist.map(step => `<li>${step}</li>`).join("")}</ul><button class="download" type="button">Download JSON</button>`;
      article.querySelector(".download").addEventListener("click", () => {
        const blob = new Blob([JSON.stringify(item, null, 2)], { type: "application/json" });
        const link = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `${item.part}.json` });
        link.click(); URL.revokeObjectURL(link.href);
      });
      return article;
    }));
  };
  const inspect = async () => {
    if (!selectedFile || elements.analyze.classList.contains("loading")) return;
    const token = ++requestToken;
    setBusy(true); elements.progress.hidden = false; elements.progressBar.style.width = "18%";
    say("Preparing image and validating capture.");
    const body = new FormData(); body.append("image", selectedFile);
    const timer = setTimeout(() => { if (token === requestToken) elements.progressBar.style.width = "72%"; }, 450);
    try {
      const response = await fetch("/api/detect", { method: "POST", body });
      const payload = await response.json();
      if (token !== requestToken) return;
      if (!response.ok || !payload.success) throw new Error(payload.error || "Inspection request failed.");
      elements.progressBar.style.width = "100%"; renderResult(payload);
      say(`Report complete · ${payload.summary.count} candidate${payload.summary.count === 1 ? "" : "s"}.`, "ok");
    } catch (error) {
      if (token === requestToken) say(error.message, "error");
    } finally {
      clearTimeout(timer);
      if (token === requestToken) { setBusy(false); setTimeout(() => elements.progress.hidden = true, 500); }
    }
  };
  const loadHealth = async () => {
    try {
      const response = await fetch("/api/health"); if (!response.ok) throw new Error();
      const payload = await response.json();
      elements.health.classList.add("online");
      elements.health.lastElementChild.textContent = `${payload.inference_mode} online · ${payload.supported_parts} parts`;
    } catch { elements.health.classList.add("offline"); elements.health.lastElementChild.textContent = "Inspection service unavailable"; }
  };
  elements.browse.addEventListener("click", () => elements.file.click());
  elements.dropzone.addEventListener("click", event => { if (event.target === elements.dropzone || event.target.closest(".drop-inner")) elements.file.click(); });
  elements.dropzone.addEventListener("keydown", event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); elements.file.click(); } });
  elements.file.addEventListener("change", () => setFile(elements.file.files[0]));
  ["dragenter", "dragover"].forEach(type => elements.dropzone.addEventListener(type, event => { event.preventDefault(); elements.dropzone.classList.add("dragging"); }));
  ["dragleave", "drop"].forEach(type => elements.dropzone.addEventListener(type, event => { event.preventDefault(); elements.dropzone.classList.remove("dragging"); if (type === "drop") setFile(event.dataTransfer.files[0]); }));
  elements.cameraBtn.addEventListener("click", async () => {
    if (cameraStream) { stopCamera(); elements.camera.hidden = true; elements.cameraBtn.textContent = "Open camera"; elements.capture.disabled = true; return; }
    try {
      cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1280 } } });
      elements.camera.srcObject = cameraStream; await elements.camera.play();
      elements.camera.hidden = false; elements.cameraBtn.textContent = "Close camera"; elements.capture.disabled = false; say("Camera ready. Capture a centered component.");
    } catch { say("Camera access denied or unavailable. Browse a file instead.", "error"); }
  });
  elements.capture.addEventListener("click", () => {
    elements.camera.toBlob(blob => setFile(new File([blob], `capture-${Date.now()}.jpg`, { type: "image/jpeg" })), "image/jpeg", .92);
  });
  elements.analyze.addEventListener("click", inspect);
  elements.reset.addEventListener("click", clearSelection);
  elements.languageForm.addEventListener("submit", async event => {
    event.preventDefault();
    const button = elements.languageForm.querySelector("button"); const original = button.textContent;
    button.disabled = true; button.textContent = "Matching";
    try {
      const response = await fetch("/api/text", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query: elements.query.value }) });
      const payload = await response.json(); if (!response.ok || !payload.success) throw new Error(payload.error || "No match found.");
      renderResult(payload); say("Language match loaded.", "ok");
    } catch (error) { say(error.message, "error"); } finally { button.disabled = false; button.textContent = original; }
  });
  window.addEventListener("beforeunload", stopCamera);
  loadHealth();
})();
