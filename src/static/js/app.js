// Small conveniences. Everything still works with JavaScript turned off.
"use strict";

document.querySelectorAll(".needs-js").forEach((el) => { el.hidden = false; });

// Filters apply as soon as a list changes.
document.querySelectorAll("form[data-autosubmit]").forEach((form) => {
  form.classList.add("is-auto");
  // On phones the filters stay folded away until asked for, or while one is in use.
  const toggle = form.querySelector(".filter-toggle");
  if (toggle) {
    toggle.setAttribute("aria-expanded", form.classList.contains("is-open"));
    toggle.addEventListener("click", () => {
      toggle.setAttribute("aria-expanded", form.classList.toggle("is-open"));
    });
  }
  form.querySelectorAll("select, input[type=date]").forEach((input) => {
    input.addEventListener("change", () => {
      if (input.name === "category" && form.elements.group) form.elements.group.value = "";
      form.requestSubmit();
    });
  });
  // Leave empty filters out of the address.
  form.addEventListener("submit", () => {
    form.querySelectorAll("input, select").forEach((el) => { if (!el.value) el.disabled = true; });
  });
  window.addEventListener("pageshow", () => {
    form.querySelectorAll("input, select").forEach((el) => { el.disabled = false; });
  });
});

document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-confirm]");
  if (button && !window.confirm(button.dataset.confirm)) event.preventDefault();
  if (event.target.closest("[data-print]")) window.print();
  document.querySelectorAll("details.menu[open]").forEach((menu) => {
    if (!menu.contains(event.target)) menu.open = false;
  });
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    document.querySelectorAll("details.menu[open]").forEach((menu) => {
      menu.open = false;
      menu.querySelector("summary").focus();
    });
  }
});

// Another location on the item form.
document.querySelectorAll("[data-stock-rows]").forEach((rows) => {
  const total = rows.querySelector("[name$=TOTAL_FORMS]");
  const template = rows.querySelector("template");
  const add = rows.querySelector("[data-add-row]");
  add.addEventListener("click", () => {
    const holder = document.createElement("div");
    holder.innerHTML = template.innerHTML.replaceAll("__prefix__", total.value);
    const row = holder.firstElementChild;
    add.before(row);
    total.value = Number(total.value) + 1;
    row.querySelector("select").focus();
  });
  rows.addEventListener("change", (event) => {
    if (event.target.name && event.target.name.endsWith("-DELETE")) {
      event.target.closest(".stock-row").classList.toggle("is-removed", event.target.checked);
    }
  });
});

// The appearance page shows each choice as it is made.
document.querySelectorAll("form[data-live-look]").forEach((form) => {
  const names = { theme: "theme", mode: "mode", font: "font", text_size: "size", density: "density" };
  form.addEventListener("change", (event) => {
    const key = names[event.target.name];
    if (key) document.documentElement.dataset[key] = event.target.value;
  });
});

// Putting something in a box: matches appear while typing.
document.querySelectorAll("form[data-live]").forEach((form) => {
  const target = document.querySelector(form.dataset.live);
  const input = form.elements.q;
  let timer;
  let latest = 0;
  form.classList.add("is-live");
  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const turn = ++latest;
      const address = `${form.action}?part=1&q=${encodeURIComponent(input.value)}`;
      try {
        const answer = await fetch(address, { redirect: "manual" });
        if (turn !== latest) return;
        if (answer.ok) target.innerHTML = await answer.text();
        else form.requestSubmit(); // signed out meanwhile: let the browser go to the sign-in page
      } catch {
        // No connection. Pressing Enter still works once it is back.
      }
    }, 200);
  });
});
