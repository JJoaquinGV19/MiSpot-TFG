document.addEventListener("DOMContentLoaded", function () {
    console.log("form_alojamientos.js cargado correctamente");

    const formAlojamiento = document.getElementById("form-alojamiento");
    const inputDireccion = document.getElementById("id_direccion");
    const inputLatitud = document.getElementById("id_latitud");
    const inputLongitud = document.getElementById("id_longitud");
    const btnBuscar = document.getElementById("buscar-direccion");
    const mapaDiv = document.getElementById("mapa-registro");

    if (inputDireccion && inputLatitud && inputLongitud && btnBuscar && mapaDiv && typeof L !== "undefined") {
        const latInicial = inputLatitud.value
            ? parseFloat(inputLatitud.value.replace(",", "."))
            : 40.416775;

        const lngInicial = inputLongitud.value
            ? parseFloat(inputLongitud.value.replace(",", "."))
            : -3.703790;

        const tieneCoordenadas = inputLatitud.value && inputLongitud.value;

        const mapa = L.map("mapa-registro").setView(
            [latInicial, lngInicial],
            tieneCoordenadas ? 16 : 6
        );

        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            referrerPolicy: "origin-when-cross-origin",
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        }).addTo(mapa);

        const marcador = L.marker([latInicial, lngInicial], {
            draggable: true
        }).addTo(mapa);

        function guardarCoordenadas(lat, lng) {
            inputLatitud.value = lat.toFixed(6);
            inputLongitud.value = lng.toFixed(6);
        }

        function obtenerDireccionDesdeCoordenadas(lat, lng) {
            const url = `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&zoom=18&addressdetails=1&accept-language=es`;

            inputDireccion.value = "Buscando dirección...";

            fetch(url)
                .then(function (response) {
                    return response.json();
                })
                .then(function (data) {
                    if (data && data.display_name) {
                        inputDireccion.value = data.display_name;
                    } else {
                        inputDireccion.value = "";
                        alert("No se pudo obtener una dirección para ese punto.");
                    }
                })
                .catch(function (error) {
                    console.error(error);
                    inputDireccion.value = "";
                    alert("Hubo un error obteniendo la dirección.");
                });
        }

        marcador.on("dragend", function () {
            const posicion = marcador.getLatLng();

            guardarCoordenadas(posicion.lat, posicion.lng);
            obtenerDireccionDesdeCoordenadas(posicion.lat, posicion.lng);
        });

        mapa.on("click", function (e) {
            marcador.setLatLng(e.latlng);

            guardarCoordenadas(e.latlng.lat, e.latlng.lng);
            obtenerDireccionDesdeCoordenadas(e.latlng.lat, e.latlng.lng);
        });

        btnBuscar.addEventListener("click", function () {
            const direccion = inputDireccion.value.trim();

            if (!direccion) {
                alert("Escribe una dirección antes de buscar.");
                return;
            }

            btnBuscar.disabled = true;
            btnBuscar.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> Buscando';

            const url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(direccion)}&limit=1&addressdetails=1&accept-language=es`;

            fetch(url)
                .then(function (response) {
                    return response.json();
                })
                .then(function (data) {
                    if (!data || data.length === 0) {
                        alert("No se encontró esa dirección. Prueba con calle, número, ciudad y país.");
                        return;
                    }

                    const resultado = data[0];
                    const lat = parseFloat(resultado.lat);
                    const lng = parseFloat(resultado.lon);

                    mapa.setView([lat, lng], 17);
                    marcador.setLatLng([lat, lng]);
                    guardarCoordenadas(lat, lng);

                    if (resultado.display_name) {
                        inputDireccion.value = resultado.display_name;
                    }
                })
                .catch(function (error) {
                    console.error(error);
                    alert("Hubo un error buscando la dirección.");
                })
                .finally(function () {
                    btnBuscar.disabled = false;
                    btnBuscar.innerHTML = '<i class="fa-solid fa-location-crosshairs me-1"></i> Buscar';
                });
        });

        if (formAlojamiento) {
            formAlojamiento.addEventListener("submit", function (e) {
                if (!inputDireccion.value.trim()) {
                    e.preventDefault();
                    alert("Debes escribir una dirección.");
                    return;
                }

                if (!inputLatitud.value || !inputLongitud.value) {
                    e.preventDefault();
                    alert("Debes buscar la dirección o colocar el marcador en el mapa.");
                    return;
                }
            });
        }
    }

    const inputImagenes = document.getElementById("id_imagenes");
    const previewImagenes = document.getElementById("preview-imagenes");

    if (inputImagenes && previewImagenes) {
        console.log("Input de imágenes encontrado");

        let imagenesSeleccionadas = [];

        function actualizarInputImagenes() {
            const dataTransfer = new DataTransfer();

            imagenesSeleccionadas.forEach(function (imagen) {
                dataTransfer.items.add(imagen);
            });

            inputImagenes.files = dataTransfer.files;

            console.log("Imágenes actuales en input:", inputImagenes.files.length);
        }

        function mostrarPreviewImagenes() {
            previewImagenes.innerHTML = "";

            imagenesSeleccionadas.forEach(function (imagen, index) {
                const columna = document.createElement("div");
                columna.className = "col-6";

                const contenedor = document.createElement("div");
                contenedor.className = "ms-preview-imagen-contenedor";

                const img = document.createElement("img");
                img.src = URL.createObjectURL(imagen);
                img.alt = "Vista previa";
                img.className = "ms-img-preview-subida";

                const botonEliminar = document.createElement("button");
                botonEliminar.type = "button";
                botonEliminar.className = "ms-btn-eliminar-imagen";
                botonEliminar.innerHTML = "×";

                botonEliminar.addEventListener("click", function () {
                    imagenesSeleccionadas.splice(index, 1);
                    actualizarInputImagenes();
                    mostrarPreviewImagenes();
                });

                contenedor.appendChild(img);
                contenedor.appendChild(botonEliminar);

                columna.appendChild(contenedor);
                previewImagenes.appendChild(columna);
            });
        }

        inputImagenes.addEventListener("change", function () {
            const nuevasImagenes = Array.from(this.files);

            console.log("Nuevas imágenes elegidas:", nuevasImagenes.length);

            nuevasImagenes.forEach(function (imagen) {
                if (!imagen.type.startsWith("image/")) {
                    return;
                }

                const yaExiste = imagenesSeleccionadas.some(function (imagenGuardada) {
                    return (
                        imagenGuardada.name === imagen.name &&
                        imagenGuardada.size === imagen.size &&
                        imagenGuardada.lastModified === imagen.lastModified
                    );
                });

                if (!yaExiste) {
                    imagenesSeleccionadas.push(imagen);
                }
            });

            actualizarInputImagenes();
            mostrarPreviewImagenes();
        });
    } else {
        console.log("No se encontró el input de imágenes o el contenedor preview");
    }

    const serviciosGrid = document.getElementById("servicios-grid");
    const resumenServicios = document.getElementById("resumen-servicios");

    if (serviciosGrid && resumenServicios) {
        const checkboxes = document.querySelectorAll('input[name="servicios_incluidos"]');
        const tarjetas = serviciosGrid.querySelectorAll(".ms-servicio-card");

        function actualizarResumen() {
            const seleccionados = [];

            tarjetas.forEach(function (tarjeta) {
                const servicioId = tarjeta.dataset.id;
                const checkbox = document.querySelector(`input[name="servicios_incluidos"][value="${servicioId}"]`);

                if (checkbox && checkbox.checked) {
                    tarjeta.classList.add("active");
                    seleccionados.push({
                        nombre: tarjeta.dataset.nombre,
                        icono: tarjeta.dataset.icon
                    });
                } else {
                    tarjeta.classList.remove("active");
                }
            });

            if (seleccionados.length === 0) {
                resumenServicios.innerHTML = '<span class="text-muted small">Todavía no has seleccionado servicios.</span>';
                return;
            }

            resumenServicios.innerHTML = seleccionados.map(function (servicio) {
                return `
                    <span class="ms-chip-servicio">
                        <i class="fa-solid ${servicio.icono} me-1"></i>
                        ${servicio.nombre}
                    </span>
                `;
            }).join("");
        }

        tarjetas.forEach(function (tarjeta) {
            tarjeta.addEventListener("click", function () {
                const servicioId = tarjeta.dataset.id;
                const checkbox = document.querySelector(`input[name="servicios_incluidos"][value="${servicioId}"]`);

                if (!checkbox) {
                    return;
                }

                checkbox.checked = !checkbox.checked;
                actualizarResumen();
            });
        });

        checkboxes.forEach(function (checkbox) {
            checkbox.addEventListener("change", actualizarResumen);
        });

        actualizarResumen();
    }
});