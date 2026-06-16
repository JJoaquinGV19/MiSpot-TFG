document.addEventListener("DOMContentLoaded", function () {
    iniciarCalendarioReserva();
    iniciarRatingValoracion();
    abrirModalValoracionSiProcede();
    iniciarSelectorReservas();
});


function iniciarCalendarioReserva() {
    const fechasOcupadasElement = document.getElementById("fechas-ocupadas");
    const inputInicio = document.getElementById("id_fecha_inicio");
    const inputFin = document.getElementById("id_fecha_fin");

    if (!fechasOcupadasElement || !inputInicio || !inputFin) {
        return;
    }

    if (typeof flatpickr === "undefined") {
        console.error("Flatpickr no está cargado.");
        return;
    }

    let fechasOcupadas = [];

    try {
        fechasOcupadas = JSON.parse(fechasOcupadasElement.textContent);
    } catch (error) {
        console.error("Error leyendo las fechas ocupadas:", error);
        fechasOcupadas = [];
    }

    const calendarioFin = flatpickr(inputFin, {
        dateFormat: "Y-m-d",
        minDate: "today",
        disable: fechasOcupadas,
        locale: "es",
        disableMobile: true
    });

    flatpickr(inputInicio, {
        dateFormat: "Y-m-d",
        minDate: "today",
        disable: fechasOcupadas,
        locale: "es",
        disableMobile: true,

        onChange: function (selectedDates) {
            if (selectedDates.length === 0) {
                return;
            }

            const fechaInicio = selectedDates[0];

            calendarioFin.set("minDate", fechaInicio);

            if (calendarioFin.selectedDates.length > 0) {
                const fechaFin = calendarioFin.selectedDates[0];

                if (fechaFin < fechaInicio) {
                    calendarioFin.clear();
                }
            }
        }
    });
}


function iniciarRatingValoracion() {
    const ratingInput = document.getElementById("id_puntuacion");
    const starButtons = document.querySelectorAll(".ms-btn-estrella");
    const ratingText = document.getElementById("rating-text");

    if (!ratingInput || starButtons.length === 0) {
        return;
    }

    function pintarEstrellas(valor) {
        starButtons.forEach(function (button) {
            const starValue = parseInt(button.dataset.value);
            const icon = button.querySelector("i");

            if (!icon) {
                return;
            }

            if (starValue <= valor) {
                icon.classList.remove("fa-regular");
                icon.classList.add("fa-solid");
                button.classList.add("active");
            } else {
                icon.classList.remove("fa-solid");
                icon.classList.add("fa-regular");
                button.classList.remove("active");
            }
        });

        if (ratingText) {
            if (valor > 0) {
                ratingText.textContent = valor + "/5";
            } else {
                ratingText.textContent = "Selecciona una puntuación";
            }
        }
    }

    starButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const valor = parseInt(button.dataset.value);

            ratingInput.value = valor;
            pintarEstrellas(valor);
        });
    });

    const valorInicial = ratingInput.value
        ? parseFloat(ratingInput.value.replace(",", "."))
        : 0;

    pintarEstrellas(valorInicial);
}


function abrirModalValoracionSiProcede() {
    const config = document.getElementById("config-detalle-reserva");
    const modalElement = document.getElementById("modalValoracion");

    if (!config || !modalElement) {
        return;
    }

    const abrirModal = config.dataset.abrirModalValoracion === "true";

    if (!abrirModal) {
        return;
    }

    if (typeof bootstrap === "undefined") {
        console.error("Bootstrap no está cargado.");
        return;
    }

    const modal = new bootstrap.Modal(modalElement);
    modal.show();
}


function iniciarSelectorReservas() {
    const botones = document.querySelectorAll("[data-ms-reserva-seccion]");
    const seccionViajes = document.getElementById("seccion-viajes");
    const seccionSolicitudes = document.getElementById("seccion-solicitudes");

    if (botones.length === 0 || !seccionViajes || !seccionSolicitudes) {
        return;
    }

    function mostrarSeccion(tipo) {
        if (tipo === "viajes") {
            seccionViajes.style.display = "block";
            seccionSolicitudes.style.display = "none";
        } else {
            seccionViajes.style.display = "none";
            seccionSolicitudes.style.display = "block";
        }

        botones.forEach(function (boton) {
            if (boton.dataset.msReservaSeccion === tipo) {
                boton.classList.add("active");
            } else {
                boton.classList.remove("active");
            }
        });
    }

    botones.forEach(function (boton) {
        boton.addEventListener("click", function () {
            mostrarSeccion(boton.dataset.msReservaSeccion);
        });
    });

    mostrarSeccion("viajes");
}