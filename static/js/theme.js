(function () {
    const root = document.documentElement;
    const btn = document.getElementById("theme-toggle");

    function apply(theme) {
        root.setAttribute("data-bs-theme", theme);
        localStorage.setItem("theme", theme);
        btn.textContent = theme === "dark" ? "Light mode" : "Dark mode";
    }

    apply(localStorage.getItem("theme") || "light");

    btn.addEventListener("click", function () {
        apply(root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark");
    });
})();
