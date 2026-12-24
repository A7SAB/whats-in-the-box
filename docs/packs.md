# Packs

A pack is one file with ready-made lists, logos for categories, or both. Under Administration, Packs, you can look at one, tick what you want, and add it.

- **Eight come with the application:** IT in an office, university or school lab, electronics lab and makerspace, workshop and maintenance, small office or school, sound and video, clinic and first aid, and kitchen and café.
- **Adding only adds.** What you already have stays as it is, also when a name is the same with other capitals. Then you can choose to take over the pack's icon and colour, but nothing happens by itself.
- **Newer lists:** add a newer file with the same `id`. It replaces the pack, and the page shows what you don't have yet.
- **Logos:** add pictures under “Add logos”, or a zip with pictures. You then choose them when you edit a category. A newer version of a logo shows up by itself.
- **Share your own:** “Make a pack of your own lists” downloads your categories with their logos and, if you tick them, models, groups and locations. Quantities, serial numbers, people and notes are never in it. Look through the names of your models and locations before you publish it.
- **Something wrong with a pack?** The page lists every problem, and gives you a text to paste into Claude or another assistant. Nothing is sent by the application itself.

Everyone who may manage categories can use packs. Adding models or locations from one also needs the permission for that.

## Add a product line

To have a whole line of products ready to choose, such as every FortiGate firewall or switch that you buy, make a pack with only `models`:

```json
"models": [
  {"category": "Firewalls", "name": "FortiGate 40F", "brand": "Fortinet", "model_number": "FG-40F"},
  {"category": "Firewalls", "name": "FortiGate 60F", "brand": "Fortinet", "model_number": "FG-60F"}
]
```

- Use the names of categories that you already have, and the models go in there. For a new category, put that in the pack too.
- One that you typed in yourself before, with other details, is marked and not ticked, so you don't get it twice.
- The models start at 0. When you receive some, open the model, or choose it under “Add item”, and only say how many and where.
- When new products come out, add them to the file and add the pack again. Only the new ones are offered.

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
| `models` | `name` (2 to 160) and `category` (both needed), `brand`, `model_number`, `part_number` (at most 120), `unit` (at most 20, normally `pcs`), `description`, `low_stock_at` (a whole number) |
| `logos` | `id`, `name`, `picture`: all needed. Only in a zip |

- `colour`: blue, sky, teal, green, olive, amber, orange, red, pink, purple, brown or slate.
- `tracking`: `counted` for things you only count, such as cables. `pieces` for things that each have their own place and borrower, such as laptops.
- `fields` says what people are asked for: `description`, `brand`, `model_number`, `part_number` and `serial_number`, each `ask`, `must` or `hide`. A serial number needs `"tracking": "pieces"`. Use `must` as little as possible: people who don't know a number type something to get past the form.
- `details` are extra questions about each piece: `label` (at most 40), `kind` (`text`, `number` or `date`) and `required` (`true` or `false`).
- A location in a cabinet or on a shelf names that in `cabinet`, and itself in `spot`. The cabinet itself is a row of its own, with its name in `spot`.
- A model's `category` must be in the same pack, or already be in the inventory.
- At most 300 categories, 300 groups, 1,000 locations, 2,000 models and 300 logos. A key that isn't in this list is refused, and so is the same name twice.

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

## For developers

`src/inventory/packs.py` reads and checks packs, and is the only code that does. `check()` takes the parsed JSON and returns clean data or every problem with its place, `plan()` compares a pack with the inventory, and `take_over()` adds the chosen rows through the normal services. None of them knows about pages or files, so an API can use the same three later. The ready-made packs are plain files in `src/inventory/ready_packs/`, and a new file there shows up by itself. When the format changes in a way that old versions can't read, raise `format_version`.
