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

// --- Places -------------------------------------------------------------------

// The buttons for what is ticked appear with the first tick. Shift takes everything in between along.
document.querySelectorAll("form[data-ticks]").forEach((bar) => {
  const ticks = [...document.querySelectorAll(`[data-tick][form="${bar.id}"]`)];
  const count = bar.querySelector(".pick-count");
  const hint = count.textContent;
  const inside = [...document.querySelectorAll("[data-inside]")].map((button) => {
    const numbers = new Set(button.dataset.inside.split(","));
    return { button, own: ticks.filter((tick) => numbers.has(tick.value)) };
  });
  let last = null;
  function show() {
    const picked = ticks.filter((tick) => tick.checked).length;
    bar.classList.toggle("has-picks", picked > 0);
    bar.querySelectorAll("button").forEach((button) => { button.hidden = !picked; });
    count.textContent = picked ? `${picked} ticked` : hint;
    inside.forEach(({ button, own }) => {
      const all = own.every((tick) => tick.checked);
      button.textContent = `${all ? "Untick" : "Tick"} the ${own.length > 1 ? own.length : "one"} inside`;
    });
  }
  ticks.forEach((tick) => tick.addEventListener("click", (event) => {
    if (event.shiftKey && last && last !== tick) {
      const ends = [ticks.indexOf(last), ticks.indexOf(tick)];
      ticks.slice(Math.min(...ends), Math.max(...ends) + 1).forEach((other) => { other.checked = tick.checked; });
    }
    last = tick;
    show();
  }));
  inside.forEach(({ button, own }) => button.addEventListener("click", () => {
    const on = !own.every((tick) => tick.checked);
    own.forEach((tick) => { tick.checked = on; });
    show();
  }));
  bar.querySelector("[data-untick]").addEventListener("click", () => {
    ticks.forEach((tick) => { tick.checked = false; });
    show();
  });
  window.addEventListener("pageshow", show); // the browser puts ticks back after “Back”
  show();
});

// Choosing a place: what will happen is said before it happens, and a long list can be searched.
function prepareWhere(root) {
  root.querySelectorAll("[data-where]").forEach((where) => {
    const form = where.closest("form");
    const find = where.querySelector("[data-where-find]");
    const outcome = form.querySelector("[data-outcome]");
    const room = where.querySelector("[name=new_room]");
    if (find) {
      find.hidden = false;
      find.addEventListener("input", () => {
        const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
        where.querySelectorAll("[data-path]").forEach((choice) => {
          const path = choice.dataset.path.toLowerCase();
          choice.parentElement.hidden = !choice.checked && !words.every((word) => path.includes(word));
        });
      });
      find.addEventListener("keydown", (event) => { if (event.key === "Enter") event.preventDefault(); });
    }
    function show() {
      const chosen = where.querySelector("[name=to]:checked");
      room.required = Boolean(chosen && chosen.value === "new" && !form.noValidate);
      const path = chosen && (chosen.value === "new" ? room.value.trim() || "the new room" : chosen.dataset.path);
      let what = "";
      if (form.matches("[data-add-places]")) {
        const kind = form.querySelector("[name=kind]:checked");
        const isRoom = kind.value === "place";
        const count = Number(form.elements.count.value);
        const several = !isRoom && count > 1;
        form.querySelector("[data-not-room]").hidden = isRoom;
        form.querySelector("[data-place-name]").hidden = several;
        form.elements.name.disabled = several;
        what = several ? `${count} ${kind.dataset.many}, named after their numbers,`
          : form.elements.name.value.trim() || kind.dataset.one;
        outcome.hidden = isRoom || !path || !Number.isInteger(count) || count < 1 || count > 60;
        outcome.querySelector("[data-outcome-what]").textContent = what;
      } else if (outcome) {
        outcome.hidden = !path;
      }
      if (outcome) outcome.querySelector("[data-outcome-path]").textContent = path || "";
    }
    form.addEventListener("input", show);
    form.addEventListener("change", (event) => {
      show();
      if (event.target.value === "new" && event.target.name === "to") room.focus();
    });
    show();
  });
}
prepareWhere(document);

// A question that is a page of its own opens on top of the list. Without this script, or without an answer, the
// browser simply goes to that page. What the question leads to is always a normal page again.
(() => {
  if (!window.HTMLDialogElement || !document.querySelector("[data-in-dialog]")) return;
  const dialog = document.createElement("dialog");
  dialog.className = "ask-dialog";
  document.body.append(dialog);

  async function open(address, options, otherwise) {
    let body = null;
    try {
      const answer = await fetch(address, options);
      if (answer.ok) body = new DOMParser().parseFromString(await answer.text(), "text/html").querySelector("[data-ask-body]");
    } catch { /* no connection: the browser says so */ }
    if (!body) { otherwise(); return; }
    const title = body.querySelector("h1");
    title.id = "ask-title";
    dialog.setAttribute("aria-labelledby", "ask-title");
    dialog.replaceChildren(document.importNode(body, true));
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
    prepareWhere(dialog);
  }
  document.addEventListener("submit", (event) => {
    const form = event.target.closest("form[data-in-dialog]");
    const button = event.submitter;
    if (!form || event.defaultPrevented || (button && "wholePage" in button.dataset)) return;
    event.preventDefault();
    open(form.action, { method: "POST", body: new URLSearchParams(new FormData(form, button)) }, () => {
      form.removeAttribute("data-in-dialog");
      form.requestSubmit(button);
    });
  });
  document.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-in-dialog]");
    if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
      event.preventDefault();
      open(link.href, {}, () => { location.href = link.href; });
    }
    if (event.target === dialog || (dialog.contains(event.target) && event.target.closest("[data-close]"))) {
      event.preventDefault();
      dialog.close();
    }
  });
})();

// How much room is left in a text. `maxlength` drops the end of what is pasted without a word, so with this script
// the whole text stays, and the page says what is too much. The server counts in the same way: core/limits.py.
(() => {
  const counted = new WeakMap();
  const isText = (el) => el instanceof HTMLTextAreaElement
    || (el instanceof HTMLInputElement && ["text", "email", "url"].includes(el.type) && el.inputMode !== "numeric");

  function watch(el) {
    if (counted.has(el)) return counted.get(el);
    if (!isText(el) || el.maxLength < 1 || el.readOnly) return null;
    const note = document.createElement("p");
    note.className = "room-left";
    note.setAttribute("role", "status");
    counted.set(el, { most: el.maxLength, note });
    el.removeAttribute("maxlength");
    return counted.get(el);
  }
  function count(el) {
    const { most, note } = watch(el) || {};
    if (!most) return;
    const length = [...el.value.trim()].length; // an emoji is one, as on the server
    const left = most - length;
    const text = left < 0 ? `Use up to ${most} characters. This is ${length}.` : `${left} character${left === 1 ? "" : "s"} left`;
    el.setCustomValidity(left < 0 ? text : "");
    note.classList.toggle("is-over", left < 0);
    if (left > Math.max(10, most / 10)) note.remove();
    else if (note.textContent !== text || !note.isConnected) {
      note.textContent = text;
      if (!note.isConnected) el.after(note);
    }
  }
  document.addEventListener("focusin", (event) => count(event.target));
  document.addEventListener("input", (event) => count(event.target));
  if (document.activeElement) count(document.activeElement);
})();

// A file that is too large is refused before it is sent, which can take minutes on a phone. The server checks it too.
document.addEventListener("change", ({ target: input }) => {
  if (input.type !== "file") return;
  const most = Number(input.dataset.maxMb || (input.accept.includes("image/") && document.body.dataset.uploadMb));
  const next = input.nextElementSibling;
  if (next && next.classList.contains("file-problem")) next.remove();
  const large = most && [...input.files].find((file) => file.size > most * 1024 * 1024);
  if (!large) return;
  const note = document.createElement("p");
  note.className = "field-error file-problem";
  note.setAttribute("role", "alert");
  note.textContent = `“${large.name}” is ${Math.ceil(large.size / 1024 / 102.4) / 10} MB. The limit is ${most} MB.`;
  input.value = "";
  input.after(note);
});
