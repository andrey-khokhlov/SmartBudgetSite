(() => {
    const form = document.querySelector("[data-download-form]");
    if (!form) return;

    const status = form.querySelector("[data-download-status]");
    form.addEventListener("submit", () => {
        status.textContent = status.dataset.downloadStatus;
    });

    window.addEventListener("pageshow", (event) => {
        if (event.persisted) status.textContent = "";
    });
})();
