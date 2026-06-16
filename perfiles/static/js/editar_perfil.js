document.addEventListener("DOMContentLoaded", function () {
    const inputFoto = document.getElementById("id_foto_perfil");
    const previewFoto = document.getElementById("preview-foto");
    const previewPlaceholder = document.getElementById("preview-foto-placeholder");

    if (!inputFoto || !previewFoto) return;

    inputFoto.addEventListener("change", function () {
        const file = this.files[0];

        if (!file) return;

        const reader = new FileReader();

        reader.onload = function (e) {
            previewFoto.src = e.target.result;
            previewFoto.classList.remove("d-none");

            if (previewPlaceholder) {
                previewPlaceholder.classList.add("d-none");
            }
        };

        reader.readAsDataURL(file);
    });
});