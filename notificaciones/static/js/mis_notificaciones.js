document.addEventListener("DOMContentLoaded", function () {
        document.querySelectorAll(".ms-marcar-leida").forEach(function (btn) {
            btn.addEventListener("click", function () {
                const notificacionId = this.dataset.id;
                console.log("Marcar como leída:", notificacionId);
            });
        });

        const marcarTodas = document.getElementById("marcarTodas");

        if (marcarTodas) {
            marcarTodas.addEventListener("click", function () {
                console.log("Marcar todas como leídas");
            });
        }
    });