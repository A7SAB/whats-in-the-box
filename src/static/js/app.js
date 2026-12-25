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
      // The list of models follows the category and the brand, so an old choice may no longer fit.
      if (["category", "brand"].includes(input.name) && form.elements.model) form.elements.model.value = "";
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

// Rows that can be added: locations on the item form, details on the category form.
function growRows(rows) {
  const total = rows.querySelector("[name$=TOTAL_FORMS]");
  const template = rows.querySelector("template");
  const add = rows.querySelector("[data-add-row]");
  add.addEventListener("click", () => {
    const holder = document.createElement("div");
    holder.innerHTML = template.innerHTML.replaceAll("__prefix__", total.value);
    const row = holder.firstElementChild;
    add.before(row);
    total.value = Number(total.value) + 1;
    showCreate(row);
    row.querySelector("select, input:not([type=hidden])").focus();
  });
  rows.addEventListener("change", (event) => {
    if (event.target.name && event.target.name.endsWith("-DELETE")) {
      event.target.closest(".stock-row").classList.toggle("is-removed", event.target.checked);
    }
  });
}
document.querySelectorAll("[data-rows]").forEach(growRows);

// “+ New …” at the end of a list opens the fields for it, right there.
function showCreate(root) {
  root.querySelectorAll("[data-shown-for]").forEach((panel) => {
    const list = document.getElementById(panel.dataset.shownFor);
    if (list) panel.hidden = list.value !== "new";
  });
}
document.addEventListener("change", (event) => {
  if (!event.target.matches("select")) return;
  const panel = document.querySelector(`[data-shown-for="${event.target.id}"]`);
  if (!panel) return;
  panel.hidden = event.target.value !== "new";
  if (!panel.hidden) panel.querySelector("input").focus();
});
showCreate(document);

// A part of a form that only matters with one choice: data-shown-with="name=value".
document.querySelectorAll("[data-shown-with]").forEach((part) => {
  const [name, value] = part.dataset.shownWith.split("=");
  const list = part.closest("form").elements[name];
  const show = () => { part.hidden = list.value !== value; };
  part.closest("form").addEventListener("change", show); // also when the list is a set of radio buttons
  show();
});

// The editor for settings: what doesn't matter for a choice is hidden, and rows are added, moved and
// removed right here. Without this script everything is visible, and the server does it with the same buttons.
function runEditor(editor) {
  const form = editor.closest("form");
  function showParts() {
    if (!editor.isConnected) return; // another template brought another editor
    editor.querySelectorAll("[data-when]").forEach((part) => {
      const [, name, not, values] = part.dataset.when.match(/^(.+?)(!?)=(.*)$/);
      const control = form.elements[name];
      const value = control.type === "checkbox" ? (control.checked ? "on" : "") : control.value;
      part.hidden = values.split("|").includes(value) === Boolean(not);
    });
  }
  form.addEventListener("change", showParts);
  editor.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-do]");
    if (!button) return;
    event.preventDefault();
    const row = button.closest(".setup-row");
    const list = button.closest("[data-setup-list]");
    const rows = list.querySelector(".setup-rows");
    const add = list.querySelector("[data-do=add]");
    if (button.dataset.do === "add") {
      const used = [...rows.querySelectorAll("[data-number]")].map((input) => Number(input.value));
      const holder = document.createElement("ul");
      holder.innerHTML = list.querySelector("template").innerHTML.replaceAll("__row__", Math.max(-1, ...used) + 1);
      const fresh = holder.firstElementChild;
      rows.append(fresh);
      showParts();
      fresh.querySelector("input:not([type=hidden])").focus();
    } else if (button.dataset.do === "remove") {
      row.remove();
      add.focus();
    } else {
      const other = button.dataset.do === "up" ? row.previousElementSibling : row.nextElementSibling;
      if (other && button.dataset.do === "up") other.before(row);
      if (other && button.dataset.do === "down") other.after(row);
      button.focus();
    }
  });
  showParts();
}
document.querySelectorAll("[data-setup]").forEach(runEditor);

// The item form asks for what the chosen category and model need. Without this script
// every field is simply visible, and the server applies the same rules.
document.querySelectorAll("form[data-item-form]").forEach((form) => {
  const model = form.elements.model;
  const adding = form.querySelector("[data-models]"); // only when adding, not when editing
  const sections = adding ? [...model.querySelectorAll("optgroup")] : [];
  const needed = form.querySelector("[data-needed]");
  const optional = form.querySelector("[data-optional]");
  const fresh = form.querySelector("[data-new-category]");
  const about = form.querySelectorAll("[data-new-model]");
  const template = form.elements.template;
  const starts = template ? [...template.querySelectorAll("optgroup")] : [];
  const serials = form.elements.serials;
  const amount = () => form.elements["stock-0-quantity"];
  let amountTyped = Boolean(amount() && amount().value);

  const tile = () => form.querySelector("[name=category]:checked");

  // The list of models only has those of the chosen category.
  function showModels() {
    if (!adding) return;
    const chosen = tile();
    const kept = model.value;
    let some = false;
    sections.forEach((section) => {
      const fits = chosen && section.dataset.category === chosen.value;
      if (fits) model.append(section);
      else section.remove();
      some = some || fits;
    });
    model.value = kept;
    if (model.selectedIndex < 0) model.value = "new";
    adding.hidden = !some;
    if (fresh) fresh.hidden = !chosen || chosen.value !== "new";
  }

  // Of the templates only those of the chosen category, and those for anything.
  function showTemplates() {
    if (!template) return;
    const chosen = tile();
    const kept = template.value;
    starts.forEach((section) => {
      if (!chosen || !section.dataset.category || section.dataset.category === chosen.value) template.append(section);
      else section.remove();
    });
    template.value = kept;
    if (template.selectedIndex < 0) {
      template.value = "";
      askAgain();
    }
  }

  // Another model or template asks other questions. The server knows them, and what is filled in stays.
  let turn = 0;
  async function askAgain() {
    const mine = ++turn;
    const data = new FormData(form);
    [...data].forEach(([name, value]) => { if (value instanceof File) data.delete(name); });
    data.set("fill", "1");
    try {
      const answer = await fetch(form.action, { method: "POST", body: data, redirect: "manual" });
      if (!answer.ok) throw new Error();
      const page = new DOMParser().parseFromString(await answer.text(), "text/html");
      if (mine !== turn) return;
      const part = document.importNode(page.querySelector("[data-asked]"), true);
      form.querySelector("[data-asked]").replaceWith(part);
      part.querySelectorAll("[data-rows]").forEach(growRows);
      part.querySelectorAll("[data-setup]").forEach(runEditor);
      part.querySelectorAll(".needs-js").forEach((el) => { el.hidden = false; });
      // The template may fill in shared details, and decide how its warning works.
      page.querySelectorAll("fieldset[data-new-model] :is(input, textarea)[name]").forEach((from) => {
        const to = form.elements[from.name];
        if (!to || from.type === "file" || from.type === "checkbox") return;
        to.value = from.value;
        to.disabled = from.disabled;
        const [label, text] = [to, from].map((input) => input.closest(".field").querySelector("label").firstChild);
        label.textContent = text.textContent;
      });
      ["low_stock_at", "unit"].forEach((name) => {
        if (form.elements[name]) form.elements[name].closest(".field").hidden = !page.querySelector(`[name=${name}]`);
      });
      const more = page.querySelector("fieldset[data-new-model] details");
      if (more.open) form.querySelector("fieldset[data-new-model] details").open = true;
      showCreate(part);
      amountTyped = Boolean(amount() && amount().value);
      showFields();
    } catch {
      // No connection, or signed out. Saving still works: the server then asks for what is missing.
    }
  }
  form.querySelectorAll("[data-fill]").forEach((button) => { button.hidden = true; });

  function showFields() {
    const chosen = tile();
    const option = model && model.selectedOptions[0];
    const existing = option && (adding ? option.value !== "new" : !("ownModel" in option.dataset));
    about.forEach((part) => { part.hidden = Boolean(existing); });
    let category = chosen ? chosen.value : form.dataset.category;
    if (existing && !adding) category = option.dataset.category;
    const source = category && form.querySelector(`[name=category][value="${category}"]`);
    const rules = Object.fromEntries(((source && source.dataset.rules) || "").split(" ").filter(Boolean)
      .map((rule) => rule.split(":")));
    form.querySelectorAll("[data-rule]").forEach((box) => {
      const rule = rules[box.dataset.rule];
      const input = box.querySelector("input, textarea");
      const mark = box.querySelector(".optional");
      if (optional && box.dataset.rule !== "serial_number") (rule === "required" ? needed : optional).append(box);
      box.hidden = rule === "hidden" && !input.value;
      if (mark) mark.hidden = rule === "required";
    });
    form.querySelectorAll("[data-own]").forEach((own) => { own.hidden = own.dataset.own !== category; });
    if (serials) {
      const byCategory = category === "new" ? form.elements.new_category_tracking.value === "pieces"
        : source && source.dataset.tracking === "pieces";
      const { follow } = form.querySelector("[data-asked]").dataset;
      const pieces = follow ? follow === "pieces" : byCategory;
      const box = form.querySelector("[data-serials]");
      box.hidden = !serials.value && (!pieces || (byCategory && rules.serial_number === "hidden"));
      box.querySelector(".optional").hidden = rules.serial_number === "required";
    }
  }

  form.addEventListener("change", (event) => {
    if (event.target.name === "category") {
      const before = model && model.value;
      showModels();
      showTemplates();
      if (adding && model.value !== before) askAgain();
    }
    if (["category", "model", "new_category_tracking"].includes(event.target.name)) showFields();
    if (adding && event.target === model) {
      const place = form.elements["stock-0-location"];
      const usual = model.selectedOptions[0].dataset.place;
      if (usual && place && !place.value) place.value = usual;
    }
    if (adding && (event.target === model || event.target === template)) askAgain();
  });
  form.addEventListener("input", (event) => {
    if (event.target === amount()) amountTyped = Boolean(event.target.value);
    if (event.target !== serials) return;
    const lines = serials.value.split("\n");
    serials.rows = Math.min(10, lines.length);
    const count = lines.filter((line) => line.trim()).length;
    if (amount() && !amountTyped) amount().value = count || "";
  });
  if (adding && model.value !== "new" && !tile()) { // chosen before this script ran
    const own = form.querySelector(`[name=category][value="${model.selectedOptions[0].parentElement.dataset.category}"]`);
    if (own) own.checked = true;
  }
  showModels();
  showTemplates();
  showFields();
});

// A scanner ends every code with Enter. Go to the next field instead of saving.
document.querySelectorAll("[data-next]").forEach((input, index, all) => {
  input.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || !all[index + 1]) return;
    event.preventDefault();
    all[index + 1].focus();
  });
});

// Ticked items are remembered while you search and page through the catalogue.
(() => {
  const bar = document.getElementById("picked");
  if (!bar) return;
  const boxes = [...document.querySelectorAll("[data-pick]")];
  const all = document.querySelector("[data-pick-all]");
  const count = bar.querySelector(".pick-count");
  const hint = count.textContent;
  const read = () => {
    try { return new Set(JSON.parse(sessionStorage.getItem("picked") || "[]")); } catch { return new Set(); }
  };
  const picked = read();
  // The box of a model stands for all its pieces: “12,13,14”.
  const ids = (box) => box.value.split(",");

  function show() {
    boxes.forEach((box) => {
      const held = ids(box).filter((id) => picked.has(id)).length;
      box.checked = held === ids(box).length;
      box.indeterminate = held > 0 && !box.checked;
    });
    all.checked = boxes.length > 0 && boxes.every((box) => box.checked);
    all.indeterminate = !all.checked && boxes.some((box) => box.checked);
    count.textContent = picked.size ? `${picked.size} ticked` : hint;
    bar.elements.items.value = [...picked].join(",");
    bar.classList.toggle("has-picks", picked.size > 0);
    bar.querySelector("[data-pick-clear]").hidden = !picked.size;
    try { sessionStorage.setItem("picked", JSON.stringify([...picked])); } catch { /* private mode */ }
  }
  const set = (box, on) => ids(box).forEach((id) => (on ? picked.add(id) : picked.delete(id)));
  boxes.forEach((box) => box.addEventListener("change", () => { set(box, box.checked); show(); }));
  all.addEventListener("change", () => { boxes.forEach((box) => set(box, all.checked)); show(); });
  bar.querySelector("[data-pick-clear]").addEventListener("click", () => { picked.clear(); show(); });
  show();
})();

// Label sizes: ready-made ones, and how many fit on a sheet.
document.querySelectorAll("form[data-label-form]").forEach((form) => {
  const { width, height } = form.elements;
  const gap = Number(form.dataset.gap);
  function count() {
    const across = Math.floor((Number(form.dataset.maxWidth) + gap) / (Number(width.value) + gap));
    const down = Math.floor((Number(form.dataset.maxHeight) + gap) / (Number(height.value) + gap));
    const valid = width.checkValidity() && height.checkValidity();
    form.querySelector("[data-fits]").textContent = valid ? `${across * down} fit on a sheet.` : "This size doesn't fit those limits.";
  }
  form.querySelectorAll("[data-size]").forEach((button) => button.addEventListener("click", () => {
    [width.value, height.value] = button.dataset.size.split("x");
    count();
    form.requestSubmit();
  }));
  form.querySelectorAll("[data-strip]").forEach((button) => button.addEventListener("click", () => {
    form.elements.strip_height.value = button.dataset.strip;
    form.requestSubmit();
  }));
  form.addEventListener("input", count);
  count();
});

// On phones, hand the finished PDF to the mail app or anything else that takes files.
document.querySelectorAll("[data-share]").forEach((button) => {
  const probe = new File([""], "probe.pdf", { type: "application/pdf" });
  if (!navigator.canShare || !navigator.canShare({ files: [probe] })) return;
  button.hidden = false;
  // Fetched ahead of time: phones only allow sharing right after a tap.
  const ready = fetch(button.dataset.share).then((answer) => answer.blob());
  button.addEventListener("click", async () => {
    const file = new File([await ready], button.dataset.name, { type: "application/pdf" });
    try { await navigator.share({ files: [file], title: button.dataset.name }); } catch { /* closed by the person */ }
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

// Copy a text that is on the page.
document.querySelectorAll("[data-copy-from]").forEach((button) => button.addEventListener("click", async () => {
  const text = document.getElementById(button.dataset.copyFrom);
  text.select();
  try { await navigator.clipboard.writeText(text.value); button.lastChild.textContent = " Copied"; } catch { /* it is selected */ }
}));

// One tick for a whole section of a pack.
document.querySelectorAll("[data-tick-all]").forEach((part) => {
  const ticks = [...part.querySelectorAll('.pack-row > input[type="checkbox"]')];
  if (ticks.length < 3) return;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "link-button";
  const show = () => { button.textContent = ticks.some((tick) => tick.checked) ? "Untick all" : "Tick all"; };
  button.addEventListener("click", () => {
    const on = !ticks.some((tick) => tick.checked);
    ticks.forEach((tick) => { tick.checked = on; });
    show();
  });
  part.addEventListener("change", show);
  part.querySelector("ul").before(button);
  show();
});
