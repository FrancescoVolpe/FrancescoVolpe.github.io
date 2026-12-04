/*
** Main script: mobile menu, "copy email" button, project diagrams that
** print when they come into view, project recordings that play once, and
** the contact form.
** The site works without JavaScript too: this file only enhances it.
*/
(() => {
    "use strict";

    /* ---------- Mobile menu ---------- */
    const toggle = document.getElementById("menu-toggle");
    const nav = document.getElementById("site-menu");

    if (toggle && nav) {
        const isOpen = () => toggle.getAttribute("aria-expanded") === "true";
        const setOpen = (open) => {
            toggle.setAttribute("aria-expanded", String(open));
            nav.classList.toggle("is-open", open);
        };

        toggle.addEventListener("click", () => setOpen(!isOpen()));

        // Close when clicking outside the menu
        document.addEventListener("click", (e) => {
            if (isOpen() && !nav.contains(e.target) && !toggle.contains(e.target)) {
                setOpen(false);
            }
        });

        // Close with Escape and give the focus back to the button
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && isOpen()) {
                setOpen(false);
                toggle.focus();
            }
        });

        // Close when the keyboard focus leaves the menu
        nav.addEventListener("focusout", (e) => {
            const next = e.relatedTarget;
            if (isOpen() && next && !nav.contains(next) && next !== toggle) {
                setOpen(false);
            }
        });

        // Back to the desktop layout: reset the panel
        window.matchMedia("(min-width: 861px)").addEventListener("change", (e) => {
            if (e.matches) {
                setOpen(false);
            }
        });
    }

    /* ---------- Copy email button ---------- */
    document.querySelectorAll("[data-copy]").forEach((button) => {
        if (!navigator.clipboard) {
            return;
        }

        const status = button.parentElement.querySelector(".copy-status");
        let timer;
        button.hidden = false;

        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(button.dataset.copy);
                status.textContent = "Email address copied.";
            } catch {
                status.textContent = "Copy failed: please select the address instead.";
            }
            clearTimeout(timer);
            timer = setTimeout(() => {
                status.textContent = "";
            }, 4000);
        });
    });

    /* ---------- Diagrams print when they come into view ---------- */
    // CSS hides the steps only under html.flow-ready, so without this
    // script (or without IntersectionObserver) the diagrams stay visible.
    const flows = document.querySelectorAll(".flow");

    if (flows.length > 0 && "IntersectionObserver" in window) {
        document.documentElement.classList.add("flow-ready");
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-in");
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.25 });
        flows.forEach((flow) => observer.observe(flow));
    }

    /* ---------- Project recordings play once when they come into view ---------- */
    // Without this script the video keeps its native controls. It plays once
    // and stops on its last frame; the button pauses it (WCAG 2.2.2) or plays
    // it again. With "reduce motion" it never starts by itself.
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    document.querySelectorAll("video[data-play-once]").forEach((video) => {
        const button = video.closest("figure")?.querySelector(".project__toggle");
        if (!button) {
            return;
        }

        const label = button.querySelector(".project__toggle-label");
        const sync = () => {
            label.textContent = video.ended ? "replay" : video.paused ? "play" : "pause";
        };
        const play = () => video.play().catch(sync);

        video.controls = false;
        button.hidden = false;
        sync();
        ["play", "pause", "ended"].forEach((type) => video.addEventListener(type, sync));

        button.addEventListener("click", () => {
            if (video.paused) {
                play();
            } else {
                video.pause();
            }
        });

        if (!calm && "IntersectionObserver" in window) {
            const observer = new IntersectionObserver((entries) => {
                if (entries.some((entry) => entry.isIntersecting)) {
                    observer.disconnect();
                    play();
                }
            }, { threshold: 0.6 });
            observer.observe(video);
        }
    });

    /* ---------- Contact form ---------- */
    const form = document.getElementById("contact-form");

    if (form) {
        const status = document.getElementById("form-status");
        const submit = form.querySelector('[type="submit"]');
        const fields = [...form.querySelectorAll("[required]")];
        const fallbackEmail = "francesco.volpe1998@gmail.com";

        // Our own messages replace the browser bubbles, so they can be read by screen readers
        form.noValidate = true;

        const checkField = (field) => {
            const error = document.getElementById(`${field.id}-error`);
            let message = "";

            if (field.validity.valueMissing) {
                message = field.dataset.errorMissing;
            } else if (field.validity.typeMismatch) {
                message = field.dataset.errorType;
            } else if (!field.validity.valid) {
                message = field.validationMessage;
            }

            field.setAttribute("aria-invalid", message ? "true" : "false");
            if (error) {
                error.textContent = message;
            }
            return !message;
        };

        fields.forEach((field) => {
            if (field.type === "checkbox") {
                field.addEventListener("change", () => checkField(field));
            } else {
                // Check when leaving a field that was filled in, and live once it was wrong
                field.addEventListener("blur", () => {
                    if (field.value.trim() !== "") {
                        checkField(field);
                    }
                });
                field.addEventListener("input", () => {
                    if (field.getAttribute("aria-invalid") === "true") {
                        checkField(field);
                    }
                });
            }
        });

        const setStatus = (type, html) => {
            status.className = `form-status form-status--${type}`;
            status.innerHTML = html;
        };

        form.addEventListener("submit", async (e) => {
            e.preventDefault();

            const invalid = fields.filter((field) => !checkField(field));
            if (invalid.length > 0) {
                setStatus("error", "Please check the highlighted fields.");
                invalid[0].focus();
                return;
            }

            const label = submit.innerHTML;
            submit.disabled = true;
            submit.textContent = "Sending…";
            setStatus("info", "Sending your message…");

            try {
                const response = await fetch(form.action, {
                    method: "POST",
                    body: new FormData(form),
                    headers: { Accept: "application/json" },
                });

                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }

                form.reset();
                fields.forEach((field) => field.removeAttribute("aria-invalid"));
                setStatus("success", "Thank you! Your message has been sent, I'll get back to you soon.");
            } catch {
                setStatus("error", `Sorry, the message could not be sent. Please try again later or write to me at <a href="mailto:${fallbackEmail}">${fallbackEmail}</a>.`);
            } finally {
                submit.disabled = false;
                submit.innerHTML = label;
            }
        });
    }
})();
