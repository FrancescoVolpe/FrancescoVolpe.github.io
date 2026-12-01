document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("menu-toggle");
    const menu = document.getElementById("menu");

    const setMenuOpen = (open) => {
        menu.classList.toggle("is-open", open);
        toggle.setAttribute("aria-expanded", String(open));
        toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    };

    toggle.addEventListener("click", (e) => {
        e.preventDefault();
        setMenuOpen(!menu.classList.contains("is-open"));
    });

    // Close the mobile menu when clicking outside of it
    document.addEventListener("click", (e) => {
        const isClickInsideMenu = menu.contains(e.target);
        const isClickOnToggle = toggle.contains(e.target);

        if (!isClickInsideMenu && !isClickOnToggle) {
            setMenuOpen(false);
        }
    });

    // Close the mobile menu with the Escape key
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && menu.classList.contains("is-open")) {
            setMenuOpen(false);
            toggle.focus();
        }
    });

    // Skill cards: on touch screens there is no hover, so flip them on tap
    const canHover = window.matchMedia("(hover: hover)").matches;

    document.querySelectorAll(".flip-card").forEach((card) => {
        card.addEventListener("click", () => {
            if (!canHover) {
                card.classList.toggle("is-flipped");
            }
        });
    });
});
