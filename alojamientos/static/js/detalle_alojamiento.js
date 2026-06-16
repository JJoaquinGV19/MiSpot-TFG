document.addEventListener("DOMContentLoaded", function () {
    const openButtons = document.querySelectorAll("[data-ms-popup-abrir]");
    const closeButtons = document.querySelectorAll("[data-ms-popup-cerrar]");

    function openPopup(popupId) {
        const popup = document.getElementById(popupId);

        if (!popup) {
            return;
        }

        popup.classList.add("esta-abierto");
        popup.setAttribute("aria-hidden", "false");
        document.body.classList.add("ms-popup-abierto");
    }

    function closePopup(popup) {
        if (!popup) {
            return;
        }

        popup.classList.remove("esta-abierto");
        popup.setAttribute("aria-hidden", "true");
        document.body.classList.remove("ms-popup-abierto");
    }

    openButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            openPopup(button.dataset.msPopupAbrir);
        });
    });

    closeButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            closePopup(button.closest(".ms-fondo-popup"));
        });
    });

    document.querySelectorAll(".ms-fondo-popup").forEach(function (overlay) {
        overlay.addEventListener("click", function (event) {
            if (event.target === overlay) {
                closePopup(overlay);
            }
        });
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            const openedPopup = document.querySelector(".ms-fondo-popup.esta-abierto");
            closePopup(openedPopup);
        }
    });

    document.querySelectorAll(".ms-estrellas-rating").forEach(function (stars) {
        const rawRating = stars.dataset.rating || "0";
        const rating = Number(rawRating.replace(",", "."));
        const safeRating = Math.max(0, Math.min(5, isNaN(rating) ? 0 : rating));
        const percentage = (safeRating / 5) * 100;

        stars.style.setProperty("--rating-percent", percentage + "%");
    });

    const mapaDiv = document.getElementById("mapa-alojamiento");

    if (mapaDiv && typeof L !== "undefined") {
        const latitud = Number((mapaDiv.dataset.lat || "").replace(",", "."));
        const longitud = Number((mapaDiv.dataset.lng || "").replace(",", "."));
        const titulo = mapaDiv.dataset.titulo || "Alojamiento";
        const direccion = mapaDiv.dataset.direccion || "Dirección no disponible";

        if (!isNaN(latitud) && !isNaN(longitud)) {
            const mapa = L.map("mapa-alojamiento").setView([latitud, longitud], 15);

            L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
                maxZoom: 19,
                referrerPolicy: "origin-when-cross-origin",
                attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            }).addTo(mapa);

            L.marker([latitud, longitud])
                .addTo(mapa)
                .bindPopup(`
                    <strong>${titulo}</strong><br>
                    ${direccion}
                `)
                .openPopup();
        }
    }

    document.querySelectorAll(".js-eliminar-alojamiento").forEach(function (button) {
        button.addEventListener("click", function () {
            const formId = button.dataset.formId;
            confirmarEliminacionPorFormId(formId);
        });
    });
});

function confirmarEliminacionPorFormId(formId) {
    const form = document.getElementById(formId);

    if (!form) {
        return;
    }

    Swal.fire({
        title: "¿Estás seguro?",
        text: "Esta acción eliminará el alojamiento.",
        icon: "warning",
        showCancelButton: true,
        confirmButtonColor: "#dc3545",
        cancelButtonColor: "#6c757d",
        confirmButtonText: "Aceptar",
        cancelButtonText: "Cancelar",
        reverseButtons: true
    }).then(function (result) {
        if (result.isConfirmed) {
            form.submit();
        }
    });
}

function confirmarEliminacion(id) {
    confirmarEliminacionPorFormId("formEliminar-" + id);
}