(() => {
    const form = document.querySelector("[data-checkout-form]");
    if (!form) return;

    const button = form.querySelector('button[type="submit"]');
    const status = form.querySelector("[data-checkout-status]");

    form.addEventListener("submit", (event) => {
        if (button.disabled) {
            event.preventDefault();
            return;
        }
        button.disabled = true;
        status.textContent = status.dataset.checkoutStatus;
    });

    window.addEventListener("pageshow", (event) => {
        if (!event.persisted) return;
        button.disabled = false;
        status.textContent = "";
    });
})();
