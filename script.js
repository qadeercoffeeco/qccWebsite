const menuToggle = document.querySelector("[data-menu-toggle]");
const nav = document.querySelector("[data-nav]");
const contactSection = document.querySelector("#contact, [data-contact-section]");
const mobileFloatingQuery = window.matchMedia("(max-width: 1040px)");
const pricingButton = document.querySelector(".q-pricing .q-button");
const navDropdowns = [...document.querySelectorAll("[data-nav-dropdown]")];

function closeDropdowns(except = null) {
  navDropdowns.forEach((dropdown) => {
    if (dropdown !== except) dropdown.removeAttribute("open");
  });
}

function closeMenu() {
  document.body.classList.remove("menu-open");
  menuToggle?.setAttribute("aria-expanded", "false");
  closeDropdowns();
}

menuToggle?.addEventListener("click", () => {
  const isOpen = document.body.classList.toggle("menu-open");
  menuToggle.setAttribute("aria-expanded", String(isOpen));
});

nav?.addEventListener("click", (event) => {
  if (event.target instanceof HTMLAnchorElement) {
    closeMenu();
  }
});

navDropdowns.forEach((dropdown) => {
  dropdown.addEventListener("toggle", () => {
    if (dropdown.open) closeDropdowns(dropdown);
  });
});

document.addEventListener("click", (event) => {
  if (!nav?.contains(event.target) && !menuToggle?.contains(event.target)) {
    closeDropdowns();
  }
});

function updateFloatingBook() {
  const bounds = contactSection?.getBoundingClientRect();
  const contactIsVisible = bounds && bounds.top < window.innerHeight * 0.82 && bounds.bottom > 0;
  const pricing = pricingButton?.getBoundingClientRect();
  const pricingIsVisible = pricing && pricing.top < window.innerHeight && pricing.bottom > 80;
  const shouldShow = mobileFloatingQuery.matches && window.scrollY > 520
    && !contactIsVisible && !pricingIsVisible;
  document.body.classList.toggle("show-floating", shouldShow);
}

if (pricingButton && "IntersectionObserver" in window) {
  // Images and embedded forms can change the layout without a scroll event.
  new IntersectionObserver(updateFloatingBook, { rootMargin: "-80px 0px 0px" }).observe(pricingButton);
}
updateFloatingBook();
window.addEventListener("scroll", updateFloatingBook, { passive: true });
window.addEventListener("resize", updateFloatingBook, { passive: true });
mobileFloatingQuery.addEventListener?.("change", updateFloatingBook);

window.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeMenu();
  }
});
