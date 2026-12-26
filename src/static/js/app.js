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
  const saved = Number(rows.querySelector("[name$=INITIAL_FORMS]").value);

  // A removed row stays in the form, ticked and out of sight, because the server counts the rows. One that was
  // saved before leaves a line behind, so that nobody takes stock away by accident.
  function drop(row, tick) {
    tick.checked = true;
    row.hidden = true;
    if (Number(tick.name.split("-").at(-2)) >= saved) return add;
    const first = row.querySelector("select, input:not([type=hidden])");
    const name = first.selectedOptions ? first.selectedOptions[0].textContent : first.value;
    const line = document.createElement("p");
    const undo = document.createElement("button");
    const what = document.createElement("bdi");
    line.className = "dropped";
    what.textContent = name.trim() || "This row";
    undo.type = "button";
    undo.className = "link-button";
    undo.textContent = "Undo";
    undo.addEventListener("click", () => {
      tick.checked = false;
      row.hidden = false;
      line.remove();
      first.focus();
    });
    const text = document.createElement("span");
    text.append(what, " is removed when you save.");
    line.append(text, undo);
    row.after(line);
    return undo;
  }
  function prepare(row) {
    const tick = row.querySelector("[data-drop-tick] input");
    if (!tick) return;
    const button = row.querySelector("[data-drop-row]");
    row.querySelector("[data-drop-tick]").hidden = true;
    button.hidden = false;
    button.addEventListener("click", () => drop(row, tick).focus());
    if (tick.checked) drop(row, tick); // removed before the server found something else to correct
  }
  rows.querySelectorAll(".stock-row").forEach(prepare);
  add.addEventListener("click", () => {
    const holder = document.createElement("div");
    holder.innerHTML = template.innerHTML.replaceAll("__prefix__", total.value);
    const row = holder.firstElementChild;
    add.before(row);
    total.value = Number(total.value) + 1;
    showCreate(row);
    prepare(row);
    row.querySelector("select, input:not([type=hidden])").focus();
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

// Editing asks for what the chosen category needs. Without this script every field is simply visible, and the
// server applies the same rules.
document.querySelectorAll("form[data-item-form]").forEach((form) => {
  const model = form.elements.model;
  const needed = form.querySelector("[data-needed]");
  const optional = form.querySelector("[data-optional]");
  const about = form.querySelectorAll("[data-new-model]");
  const tile = () => form.querySelector("[name=category]:checked");

  function showFields() {
    const chosen = tile();
    const option = model && model.selectedOptions[0];
    const existing = option && !("ownModel" in option.dataset);
    about.forEach((part) => { part.hidden = Boolean(existing); });
    const category = existing ? option.dataset.category : chosen ? chosen.value : form.dataset.category;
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
  }

  form.addEventListener("change", (event) => {
    if (["category", "model"].includes(event.target.name)) showFields();
  });
  showFields();
});

// Adding: the lists get shorter while somebody types, and what they typed can always be started.
document.querySelectorAll("[data-pick-item]").forEach((form) => {
  const plain = (text) => text.toLowerCase().replace(/\s+/g, "");
  const name = form.elements.name;
  const own = form.querySelector("[data-own]");
  const rows = [...form.querySelectorAll("[data-name]")];
  const starts = [...form.querySelectorAll("[data-starts] b")];
  const here = rows.filter((row) => !row.closest("[data-new]"));
  function shorten() {
    const typed = plain(name.value);
    rows.forEach((row) => {
      const text = plain(row.dataset.name);
      row.hidden = !text.includes(typed);
    });
    own.hidden = !typed || here.some((row) => plain(row.querySelector("b").textContent) === typed);
    own.querySelector("[data-typed]").textContent = name.value.trim();
    form.querySelectorAll("[data-choices]").forEach((list) => {
      list.hidden = ![...list.querySelectorAll("li")].some((row) => !row.hidden);
    });
    if (typed.length > 2 && starts.some((start) => plain(start.textContent).includes(typed))) {
      form.querySelector("[data-starts]").open = true;
    }
  }
  name.addEventListener("input", shorten);
  shorten();
});

// Adding: another detail gets its own fields right here. Without this script the button asks the server for them.
document.querySelectorAll("[data-details]").forEach((details) => {
  const total = details.querySelector("[name$=TOTAL_FORMS]");
  const add = details.querySelector("[data-add-detail]");
  details.addEventListener("click", (event) => {
    if (event.target.closest("[data-add-detail]")) {
      event.preventDefault();
      const holder = document.createElement("div");
      holder.innerHTML = details.querySelector("template").innerHTML.replaceAll("__prefix__", total.value);
      const row = holder.firstElementChild;
      row.querySelectorAll(".needs-js").forEach((el) => { el.hidden = false; });
      add.parentElement.before(row);
      total.value = Number(total.value) + 1;
      row.querySelector("input").focus();
    } else if (event.target.closest("[data-drop-detail]")) {
      event.target.closest("[data-detail]").remove(); // the server ignores a number that isn't there
      add.focus();
    }
  });
});

// Adding: the number of serial numbers says how many there are.
document.querySelectorAll("form[data-add-item]").forEach((form) => {
  const { serials } = form.elements;
  const amount = form.elements["stock-0-quantity"];
  if (!serials || !amount) return;
  let typed = Boolean(amount.value);
  amount.addEventListener("input", () => { typed = Boolean(amount.value); });
  serials.addEventListener("input", () => {
    const lines = serials.value.split("\n");
    serials.rows = Math.min(10, lines.length);
    if (!typed) amount.value = lines.filter((line) => line.trim()).length || "";
  });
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

// A button that works on what is ticked asks for it, right there, when nothing is. The server checks it too.
document.querySelectorAll("form[data-ask-tick]").forEach((form) => {
  const ticks = [...form.elements].filter((el) => el.type === "checkbox" && el.name === form.dataset.askTick);
  const note = document.createElement("p");
  note.className = "asked";
  note.setAttribute("role", "alert");
  const chosen = () => ticks.some((tick) => tick.checked)
    || Boolean(form.elements.items && form.elements.items.value); // ticked on another page of the catalogue
  const mark = (on) => ticks.forEach((tick) => tick.classList.toggle("is-asked", on));
  form.addEventListener("submit", (event) => {
    if (chosen() || (event.submitter && "askNothing" in event.submitter.dataset)) return;
    event.preventDefault();
    note.remove(); // so that it is read out again
    note.textContent = form.dataset.ask;
    const button = event.submitter || form.querySelector("button:not([type=button])");
    if (form.classList.contains("pickbar")) form.prepend(note);
    else button.before(note);
    mark(true);
  });
  const settle = () => {
    if (!note.isConnected || !chosen()) return;
    note.remove();
    mark(false);
  };
  document.addEventListener("change", settle);
  document.addEventListener("click", settle); // “Tick all”
});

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
const tickAll = [];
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
    tickAll.forEach((update) => update()); // a part can be inside another one
  });
  tickAll.push(show);
  part.addEventListener("change", show);
  part.querySelector("[data-tick-here], ul").before(button);
  show();
});
