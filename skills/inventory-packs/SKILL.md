---
name: inventory-packs
description: Use when someone wants to make, extend or repair a pack (ready-made lists or category logos) for the What's in the Box inventory, or pastes an error from its Packs page.
---

# Inventory packs for What's in the Box

What's in the Box is a self-hosted inventory. A *pack* is a JSON file with ready-made lists (categories, groups, locations, models), or a zip with that file and logos for categories. People add one under **Administration, Packs**. You can't reach their server: you make or correct the file, and they add it.

## Find out what they need

Work out which of these it is, and start with what they gave you instead of asking for more:

1. **A refused pack.** They paste a text that starts with “Please correct this pack”, or a list such as `categories 2.icon: …`. The number counts from 1. Correct every line in the list, keep everything else as it was, and give back the whole pack.
2. **A new pack** for a kind of place: a chemistry lab, a repair shop, a school. Ask at most two questions, only if the answer changes the list: what do they lend or repair piece by piece, and what do they only count? Otherwise choose and say what you chose.
3. **A newer list.** Keep the same `id`, raise `version`, and only add or correct rows. Adding a pack never changes or deletes what is already in the inventory, so say so if they expect it to: they rename or archive those by hand.
4. **A spreadsheet or a loose list** that must become a pack. Quantities and serial numbers don't belong in a pack. If they want those in too, make a CSV for **Catalogue, Import** as well, and ask them to download the template there and paste its first line, so that the columns match their version.
5. **The products of one manufacturer.** Give each model its `brand`, always spelled the same, and a `model_number` only if you are sure of it: the Packs page can then show one manufacturer. For a plain list in one category, tell them about **Packs, Type a list**, where they paste the names themselves.
6. **A way to add new things.** When they will keep adding things of one kind that aren't known yet, add an entry in `templates` (format 2) with the settings for that kind, instead of guessing models.
7. **Logos.** They can add loose pictures themselves under “Add logos”. Make a zip only when the logos must belong to categories in a pack.

## Rules for a good pack

- Use names that people say out loud: “Beaker 250 ml”, not a catalogue number. One model with `versions` when only the size, color or type differs (format 2, below); otherwise one model for each.
- Never invent serial numbers, part numbers, brands or safety data. Leave a key out if you don't know it.
- Keep it small: 5 to 12 categories, and models only for what nearly everyone there has.
- `pieces` for things that are lent, repaired or calibrated; `counted` for the rest.
- `must` only where a missing answer is a real problem. Prefer `ask`.
- Leave personal names, addresses and patient or student data out.
- Write names in the language they use. Keys and fixed values stay in English.

## The format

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
| `models` | `name` (2 to 160) and `category` (both needed), `brand`, `model_number`, `part_number` (at most 120), `unit` (at most 20, normally `pcs`), `description`, `low_stock_at` (a whole number) |
| `logos` | `id`, `name`, `picture`: all needed. Only in a zip |

- `colour`: blue, sky, teal, green, olive, amber, orange, red, pink, purple, brown or slate.
- `tracking`: `counted` for things you only count, such as cables. `pieces` for things that each have their own place and borrower, such as laptops.
- `fields` says what people are asked for: `description`, `brand`, `model_number`, `part_number` and `serial_number`, each `ask`, `must` or `hide`. A serial number needs `"tracking": "pieces"`. Use `must` as little as possible: people who don't know a number type something to get past the form.
- `details` are extra questions about each piece: `label` (at most 40), `kind` (`text`, `number` or `date`) and `required` (`true` or `false`).
- A location in a cabinet or on a shelf names that in `cabinet`, and itself in `spot`. The cabinet itself is a row of its own, with its name in `spot`.
- A model's `category` must be in the same pack, or already be in the inventory.
- At most 300 categories, 300 groups, 1,000 locations, 2,000 models and 300 logos. A key that isn't in this list is refused, and so is the same name twice.

With logos, the zip holds `pack.json` and the pictures (PNG, JPEG or WebP, no SVG, at most 5 MB each). Add `"logos": [{"id": "microscope", "name": "Microscope", "picture": "pictures/microscope.png"}]` to the pack, and `"logo": "microscope"` next to `icon` in the category.

## Format 2: versions, settings and templates

Versions of the application after 1.6.1 also read `"format_version": 2`. Use it only when somebody needs one of these keys, because older versions refuse it. Everything above stays the same.

```json
{"category": "Gloves", "name": "Nitrile gloves", "unit": "boxes", "low_stock_at": 2,
 "settings": {"alert": {"scope": "version"},
              "attributes": [{"label": "Size", "kind": "choice", "level": "version", "required": true}]},
 "versions": ["S", "M", "L"]}
```

| Where | Keys |
| --- | --- |
| A model | `settings`; `values`, for what is the same for all, such as `{"Material": "PLA"}`; `versions`: a text when one attribute has the level `version`, otherwise `{"values": {"Size": "S"}, "low_stock_at": 2, "alert_on": false}` |
| `settings` | `tracking` (`label`, `counted`, `pieces`), `comes_back`, `alert` (`on`, and `scope`: `total` or `version`), `conditions`, `attributes`, `batches`, `expiry_days`, `check_days` |
| An entry of `conditions` | `name`, `meaning` (`fine`, `low`, `none`), `counts` for the low alert, `stops` taking. At most 20, and one must be `fine`. With `label` one must be `none` |
| An entry of `attributes` | `label`, `kind` (`text`, `number`, `date`, `choice`, `colour`, `yesno`), `level` (`item`, `version`, `piece`), `required` (always ask; `true` for the level `version` if left out), `warn_days` for a date, `choices` |
| The pack | `attributes`: `label`, `kind`, `choices`, to describe a shared attribute once. `templates`: `name`, and optional `category`, `details`, `low_stock_at`, `settings` with `locks` |

The number to warn at is always `low_stock_at`, never inside `alert`. Quantities never belong in a pack.

## Icons

Use only these names. If none fits, use `package`.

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

## Before you give it back

Check it, with code if you can run it: it parses as JSON, every `icon` and `colour` is in the lists above, every model's `category` exists in the pack or in their inventory, no name is there twice (capitals don't count), nothing is longer than allowed, and there are no other keys, comments or trailing commas.

Give the **whole** pack: as a `.json` file if you can make files, otherwise in one code block. Then say in a few lines what you made or corrected, what you guessed, and how to add it: Administration, Packs, “Add a pack file”, choose the file or paste the text, then tick what they want. Nothing changes in the inventory until they do that.

If the page still refuses it, ask them to paste the new text from the page.

## Other problems

For anything that isn't a pack, help with what they paste, such as an error from the import page. Ask an administrator to look at `./inventoryctl health` and `docker compose logs --tail 50 web` when a page doesn't open, and to leave out passwords and the `secrets` folder. Never ask for a password, a key or a backup file.
