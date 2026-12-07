(function () {
    const CHAVE_ALTO_CONTRASTE = "altoContraste";

    function aplicarContraste(ativado, botao) {
        document.body.classList.toggle("alto-contraste", ativado);

        if (!botao) {
            return;
        }

        botao.setAttribute("aria-pressed", String(ativado));
        botao.setAttribute(
            "aria-label",
            ativado
                ? "Desativar modo de alto contraste"
                : "Ativar modo de alto contraste"
        );
        botao.textContent = ativado ? "Desativar alto contraste" : "Alto contraste";
    }

    document.addEventListener("DOMContentLoaded", function () {
        const botaoContraste = document.getElementById("botaoContraste");
        const contrasteSalvo = localStorage.getItem(CHAVE_ALTO_CONTRASTE) === "ativado";

        aplicarContraste(contrasteSalvo, botaoContraste);

        if (!botaoContraste) {
            return;
        }

        botaoContraste.addEventListener("click", function () {
            const ativado = !document.body.classList.contains("alto-contraste");

            localStorage.setItem(
                CHAVE_ALTO_CONTRASTE,
                ativado ? "ativado" : "desativado"
            );

            aplicarContraste(ativado, botaoContraste);
        });
    });
})();
