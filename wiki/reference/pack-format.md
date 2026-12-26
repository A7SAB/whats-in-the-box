# Pack format

[Wiki](../README.md) › Reference

How to write a [pack](../administration/packs.md) of your own: a file with categories, models, templates, groups, locations and logos that anybody can add to their inventory. You need a text editor. If you have never written JSON, start from a pack that you download in the application, and change it.

**An assistant can write it for you.** On the page Packs, a pack with problems has **Let an assistant correct it**. It copies the problems as a text that you can paste into Claude or another assistant.

## The format

A pack without logos is one `.json` file, in UTF-8:

```json
{
  "format": "whats-in-the-box-pack",
  "format_version": 1,
  "id": "school-lab",
  "name": "School lab",
  "version": "1",
  "description": "Glassware and instruments for two classrooms.",
  "categories": [
    {
      "name": "Glassware",
      "icon": "flask-conical",
      "colour": "sky"
    },
    {
      "name": "Instruments",
      "icon": "microscope",
      "colour": "blue",
      "tracking": "pieces",
      "fields": {"serial_number": "ask", "brand": "ask"},
      "details": [{"label": "Calibration due", "kind": "date"}]
    }
  ],
  "groups": [{"name": "Teaching", "description": "Used in classes"}],
  "locations": [
    {"room": "Lab 1", "kind": "place"},
    {"room": "Lab 1", "spot": "Cabinet A", "kind": "cabinet"},
    {"room": "Lab 1", "cabinet": "Cabinet A", "spot": "Drawer 1", "kind": "drawer"}
  ],
  "models": [
    {"category": "Glassware", "name": "Beaker 250 ml"},
    {"category": "Glassware", "name": "Microscope slides", "unit": "boxes", "low_stock_at": 2}
  ]
}
```

| Part | Keys |
| --- | --- |
| The pack | `format` and `format_version`, exactly as in the example. `id`: small letters, digits and single dashes, at most 60. `name`, at most 80. Optional: `version`, `author`, `description` (at most 400) |
| `categories` | `name` (at most 80, needed), `icon`, `logo`, `colour`, `tracking`, `fields`, `details` |
| `groups` | `name` (needed), `description` (at most 200) |
| `locations` | `room` (needed), `cabinet`, `spot`, `kind`: `place`, `cabinet`, `shelf`, `box` or `drawer` |
| `models` | `name` (2 to 160) and `category` (both needed), `brand`, `model_number`, `part_number` (at most 120), `unit` (at most 20, normally `pcs`), `description`, `low_stock_at` (a whole number). In format 2 also `settings`, `values` and `versions` |
| `attributes`, `templates` | Only in format 2: see [below](#format-2-versions-settings-and-templates) |
| `logos` | `id`, `name`, `picture`: all needed. Only in a zip |

- `colour`: blue, sky, teal, green, olive, amber, orange, red, pink, purple, brown or slate.
- `tracking`: `counted` for things you only count, such as cables. `pieces` for things that each have their own place and borrower, such as laptops.
- `fields` says what people are asked for: `description`, `brand`, `model_number`, `part_number` and `serial_number`, each `ask`, `must` or `hide`. A serial number needs `"tracking": "pieces"`. Use `must` as little as possible: people who don't know a number type something to get past the form.
- `details` are extra questions about each piece: `label` (at most 40), `kind` (`text`, `number` or `date`) and `required` (`true` or `false`).
- A location in a cabinet or on a shelf names that in `cabinet`, and itself in `spot`. The cabinet itself is a row of its own, with its name in `spot`.
- A model's `category` must be in the same pack, or already be in the inventory.
- At most 300 categories, 300 groups, 1,000 locations, 2,000 models and 300 logos. A key that isn't in this list is refused, and so is the same name twice.

## Format 2: versions, settings and templates

Version 1.7 of the application also reads packs with `"format_version": 2`. They can hold everything that a [model can be set to](../inventory/model-settings.md), and [templates](../administration/templates.md).

**Which number should you write?** If you need none of the keys in this part, write `1`. Older versions of the application can then read your pack too. They refuse a pack that says `2`. In a pack that says `1`, the new keys are refused.

### A model with versions

These gloves exist in three sizes. Each size has its own count, and is low at 2 boxes:

```json
{"category": "Gloves", "name": "Nitrile gloves", "unit": "boxes", "low_stock_at": 2,
 "settings": {"alert": {"scope": "version"},
              "attributes": [{"label": "Size", "kind": "choice", "level": "version", "required": true}]},
 "versions": ["S", "M", "L"]}
```

This is one entry of `models`. It has three keys that format 1 doesn't know:

| Key | What goes in |
| --- | --- |
| `settings` | How the model works: see the next table |
| `values` | The answers that are the same for all of them, such as `{"Material": "PLA"}`. Each name must be an attribute with the level `item` |
| `versions` | At most 300 for a model, and 5,000 in a pack. A text is enough if one attribute makes the versions |

With more than one attribute, or if a version has its own number, write a version as an object:

```json
"versions": [
  {"values": {"Size": "S", "Color": "Blue"}},
  {"values": {"Size": "M", "Color": "Blue"}, "low_stock_at": 5},
  {"values": {"Size": "XL", "Color": "Blue"}, "alert_on": false}
]
```

`"alert_on": false` turns the warning off for this version.

### Settings

All of these are optional. What you leave out works as usual.

| Key | Values | On the screen |
| --- | --- | --- |
| `tracking` | `label`, `counted`, `pieces`. Without it: as the category | **How do you want to keep track?** |
| `comes_back` | `true` or `false`. Without it: pieces come back, counted things don't | **When somebody takes one** |
| `alert` | An object with `on` (`true` or `false`) and `scope`: `total` or `version`. In a template also `place` | **What to count** |
| `conditions` | At most 20 objects: see below | **Condition labels** |
| `attributes` | At most 40 objects: see below | **Attributes** |
| `batches` | `true` or `false` | **Keep batches apart** |
| `expiry_days` | 0 to 3,650. Needs `"batches": true` | **Warn this many days before a batch expires** |
| `check_days` | 0 to 3,650 | **Ask for a check when nobody looked for this many days** |
| `locks` | **Only in a template.** A list with any of `tracking`, `comes_back`, `alert`, `conditions`, `attributes`, `batches`, `check_days` | **Locked: stays as it is here** |

> [!WARNING]
> The number to warn at isn't a part of `alert`. It is always `low_stock_at`, beside `name`.

**An entry of `conditions`** is a word for how something is:

| Key | Values |
| --- | --- |
| `name` | The word, at most 40 characters. Needed |
| `meaning` | `fine` (if you leave it out), `low` or `none`. One entry must be `fine`. With `"tracking": "label"`, one must also be `none` |
| `counts` | `false` if these don't count for the low alert, such as opened packs |
| `stops` | `true` if nobody can take it while it has this label |

**An entry of `attributes`** is a fact that people fill in:

| Key | Values |
| --- | --- |
| `label` | The name, at most 40 characters. Needed |
| `kind` | `text` (if you leave it out), `number`, `date`, `choice`, `colour` or `yesno` |
| `level` | `item`: the same for all of them (if you leave it out). `version`: can differ, and each is counted apart. `piece`: different for each |
| `required` | `true` if it is always asked. If you leave it out: `true` for the level `version`, otherwise `false`. A version may leave out what isn't required |
| `warn_days` | Only for a date: 0 to 3,650 |
| `choices` | Only for `choice` and `colour`: a list of texts, or of objects such as `{"name": "Navy", "colour": "blue"}`. The colours are those of the categories |

### Attributes that are used more than once

If five models have the attribute “Size”, you don't have to repeat its kind and choices. Describe it once for the whole pack, and use only its `label` in the settings:

```json
"attributes": [
  {"label": "Size", "kind": "choice", "choices": ["S", "M", "L"]}
]
```

If a model or template gives `choices` of its own, those take the place of the ones for the whole pack. Each attribute here must be used by a model or template in the same pack.

### Templates

A template is a set of settings to start new models from. A pack can have 300. Only `name` is needed:

```json
"templates": [
  {
    "name": "Gloves",
    "category": "Gloves",
    "details": {"unit": "boxes"},
    "low_stock_at": 2,
    "settings": {
      "alert": {"scope": "version"},
      "attributes": [{"label": "Size", "level": "version", "required": true}],
      "locks": ["attributes"]
    }
  }
]
```

- Without `category`, it is offered for every category.
- `details` fills in the form: `name`, `brand`, `model_number`, `part_number`, `unit` and `description`.
- Pictures of models and templates can't be in a pack.

### A date with a warning in a category

In format 2, an entry of `details` of a category can also have `warn_days`, if its kind is `date`. A device with the detail “Calibration due” then appears under [Needs attention](../inventory/needs-attention.md) in time.

## Logos

A pack with logos is a `.zip` with `pack.json` and the pictures:

```
my-pack.zip
  pack.json
  pictures/microscope.png
```

```json
"logos": [{"id": "microscope", "name": "Microscope", "picture": "pictures/microscope.png"}],
"categories": [{"name": "Instruments", "logo": "microscope", "icon": "microscope"}]
```

PNG, JPEG and WebP work, up to 5 MB each and 20 MB for the whole zip. SVG doesn't, because it can contain scripts. Logos are fitted in a square and stored again as PNG. Give the category an `icon` as well: it is used when the pack is removed. Only publish logos that you may share.

## Icons

- **Network and computers:** ethernet-port, network, router, server, brick-wall-shield, shield, wifi, cable, plug, monitor, laptop, tablet, smartphone, phone, printer, keyboard, mouse, headphones, camera, cctv, hard-drive, cpu, memory-stick, usb, battery, globe, cloud, database, satellite-dish, radio-tower, antenna, scan-barcode, bot
- **University lab:** microscope, flask-conical, flask-round, test-tube, test-tubes, beaker, pipette, atom, dna, magnet, telescope, biohazard, radiation, scale, weight, ruler, calculator, graduation-cap, snowflake, thermometer, thermometer-snowflake, gauge, waves, orbit, eye, droplet, flame
- **Electronics and electricity:** circuit-board, zap, plug-zap, battery-charging, battery-full, lightbulb, power, radio, audio-waveform, activity, solar-panel, toggle-left
- **Workshop and tools:** wrench, hammer, drill, axe, shovel, pickaxe, paint-roller, paintbrush, paint-bucket, toolbox, pocket-knife, hard-hat, construction, cog, bolt, nut, ruler-dimension-line, forklift, anvil, spray-can, cylinder
- **Medical and first aid:** briefcase-medical, stethoscope, syringe, pill, pill-bottle, tablets, heart-pulse, bandage, bed, hospital, ambulance, accessibility, bone, brain, hand-heart
- **Office and school:** pencil-ruler, pencil, pen, paperclip, scissors, sticky-note, notebook, clipboard, book, book-open, library, folder, archive, tag, stamp, mail, calendar, presentation, backpack, briefcase, id-card, key, lock, shapes, puzzle, landmark, banknote
- **Sound, video and events:** projector, tv, video, clapperboard, film, aperture, mic, speaker, music, guitar, piano, drum, disc-3, spotlight, theater, ticket, party-popper, gamepad-2, joystick
- **Kitchen and cleaning:** coffee, utensils, chef-hat, cooking-pot, refrigerator, microwave, cup-soda, glass-water, milk, apple, wheat, sandwich, salad, cake, droplets, brush-cleaning, soap-dispenser-droplet, washing-machine, trash, recycle
- **Building and furniture:** armchair, sofa, lamp, lamp-desk, lamp-ceiling, fan, air-vent, heater, door-closed, bath, toilet, house, building, fence, fire-extinguisher, siren, alarm-smoke, umbrella
- **Sport and outdoors:** dumbbell, trophy, medal, goal, volleyball, target, bike, tent, compass, mountain, map, sailboat, fishing-rod, flashlight, binoculars
- **Vehicles, garden and animals:** car, bus, truck, motorbike, tractor, plane, ship, drone, fuel, flower-2, leaf, sprout, trees, paw-print, dog, cat, fish, bird
- **Clothes, play and everything else:** shirt, glasses, watch, gem, baby, toy-brick, blocks, gift, heart, star, package, box, boxes, container, shopping-cart, shopping-bag

## Add a product line

To have a whole line of products ready to choose, such as every FortiGate firewall or switch that you buy, make a pack with only `models`. If they are all in one category, you can also [type the list](../administration/packs.md#type-a-list-of-your-own) in the application. A file can do more:

```json
"models": [
  {"category": "Firewalls", "name": "FortiGate 40F", "brand": "Fortinet", "model_number": "FG-40F"},
  {"category": "Firewalls", "name": "FortiGate 60F", "brand": "Fortinet", "model_number": "FG-60F"}
]
```

- Write the `brand` in the same way everywhere. With it, people can look at one manufacturer, also for a template with a `brand` in its `details`.
- Use the names of categories that you already have, and the models go in there. For a new category, put that in the pack too.
- One that you typed in yourself before, with other details, is marked and not ticked, so you don't get it twice.
- The models start at 0. When you receive some, open the model, or choose it under “Add item”, and only say how many and where.
- If the products differ only in a size, a length or a color, make one model with `versions` instead.
- When new products come out, add them to the file and add the pack again. Only the new ones are offered.

## When a pack is refused

The application checks a pack completely before it stores anything. It lists each problem with its place, up to 30 at once:

| Message | What to do |
| --- | --- |
| “This is not valid JSON. Line 4, character 2: …” | A comma, a quotation mark or a bracket is missing, often at the end of the line **before** the one it names |
| A key that it doesn't know | The spelling is different from the table above |
| The same name twice | Remove one. Capitals make no difference |
| A category of a model that isn't in the pack or in the inventory | Add the category to the pack |
| “This pack has format_version 3. This version of the application reads 1 and 2.” | The pack is for a newer version of the application. [Update](../server/update.md), or ask its author |
| “models 1: “versions” isn't known here. Use: …” | The pack says `"format_version": 1`. Write `2` |
| “models 1.versions: needs an attribute in the settings with “level”: “version”.” | Add the attribute that makes the versions, such as Size |
| “models 1.settings.alert: “at” isn't known here. Use: on, scope.” | Write the number as `low_stock_at`, beside the name of the model |
| “models 1.low_stock_at: doesn't go with “tracking”: “label”. The label says when it runs low.” | Remove the number, or use `counted` |
| “models 1.settings.conditions: One label must mean that you don't have it.” | Add one with `"meaning": "none"` |
| “attributes: “Size” isn't used by any template or model in this pack.” | Use it, or remove it |

## For developers

`src/inventory/packs.py` reads and checks packs, and is the only code that does. `check()` takes the parsed JSON, and returns clean data or every problem with its place. `plan()` compares a pack with the inventory. `take_over()` adds the chosen rows through the normal services. None of them knows about pages or files. The ready-made packs are plain files in `src/inventory/ready_packs/`, and a new file there shows up by itself. When the format changes in a way that old versions can't read, raise `format_version`.
