document.addEventListener("DOMContentLoaded", () => {
    const flashes = document.querySelectorAll(".flash");

    flashes.forEach(flash => {
        const timeout = 3000;

        setTimeout(() => {
            flash.style.opacity = "0";
            flash.style.transform = "translateX(20px)";

            setTimeout(() => {
                flash.remove();
            }, 300);
        }, timeout);
    });
});
