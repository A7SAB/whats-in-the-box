"""Lucide icons, all of them in static/icons.svg."""

# The icons offered for categories, set by set.
ICON_SETS = [
    ("Network and computers", [
        "ethernet-port", "network", "router", "server", "brick-wall-shield", "shield", "wifi", "cable", "plug",
        "monitor", "laptop", "tablet", "smartphone", "phone", "printer", "keyboard", "mouse", "headphones", "camera",
        "cctv", "hard-drive", "cpu", "memory-stick", "usb", "battery", "globe", "cloud", "database", "satellite-dish",
        "radio-tower", "antenna", "scan-barcode", "bot",
    ]),
    ("University lab", [
        "microscope", "flask-conical", "flask-round", "test-tube", "test-tubes", "beaker", "pipette", "atom", "dna",
        "magnet", "telescope", "biohazard", "radiation", "scale", "weight", "ruler", "calculator", "graduation-cap",
        "snowflake", "thermometer", "thermometer-snowflake", "gauge", "waves", "orbit", "eye", "droplet", "flame",
    ]),
    ("Electronics and electricity", [
        "circuit-board", "zap", "plug-zap", "battery-charging", "battery-full", "lightbulb", "power", "radio",
        "audio-waveform", "activity", "solar-panel", "toggle-left",
    ]),
    ("Workshop and tools", [
        "wrench", "hammer", "drill", "axe", "shovel", "pickaxe", "paint-roller", "paintbrush", "paint-bucket",
        "toolbox", "pocket-knife", "hard-hat", "construction", "cog", "bolt", "nut", "ruler-dimension-line",
        "forklift", "anvil", "spray-can", "cylinder",
    ]),
    ("Medical and first aid", [
        "briefcase-medical", "stethoscope", "syringe", "pill", "pill-bottle", "tablets", "heart-pulse", "bandage",
        "bed", "hospital", "ambulance", "accessibility", "bone", "brain", "hand-heart",
    ]),
    ("Office and school", [
        "pencil-ruler", "pencil", "pen", "paperclip", "scissors", "sticky-note", "notebook", "clipboard", "book",
        "book-open", "library", "folder", "archive", "tag", "stamp", "mail", "calendar", "presentation", "backpack",
        "briefcase", "id-card", "key", "lock", "shapes", "puzzle", "landmark", "banknote",
    ]),
    ("Sound, video and events", [
        "projector", "tv", "video", "clapperboard", "film", "aperture", "mic", "speaker", "music", "guitar", "piano",
        "drum", "disc-3", "spotlight", "theater", "ticket", "party-popper", "gamepad-2", "joystick",
    ]),
    ("Kitchen and cleaning", [
        "coffee", "utensils", "chef-hat", "cooking-pot", "refrigerator", "microwave", "cup-soda", "glass-water",
        "milk", "apple", "wheat", "sandwich", "salad", "cake", "droplets", "brush-cleaning", "soap-dispenser-droplet",
        "washing-machine", "trash", "recycle",
    ]),
    ("Building and furniture", [
        "armchair", "sofa", "lamp", "lamp-desk", "lamp-ceiling", "fan", "air-vent", "heater", "door-closed", "bath",
        "toilet", "house", "building", "fence", "fire-extinguisher", "siren", "alarm-smoke", "umbrella",
    ]),
    ("Sport and outdoors", [
        "dumbbell", "trophy", "medal", "goal", "volleyball", "target", "bike", "tent", "compass", "mountain", "map",
        "sailboat", "fishing-rod", "flashlight", "binoculars",
    ]),
    ("Vehicles, garden and animals", [
        "car", "bus", "truck", "motorbike", "tractor", "plane", "ship", "drone", "fuel", "flower-2", "leaf", "sprout",
        "trees", "paw-print", "dog", "cat", "fish", "bird",
    ]),
    ("Clothes, play and everything else", [
        "shirt", "glasses", "watch", "gem", "baby", "toy-brick", "blocks", "gift", "heart", "star", "package", "box",
        "boxes", "container", "shopping-cart", "shopping-bag",
    ]),
]
CATEGORY_ICONS = [name for _, names in ICON_SETS for name in names]

# Used by the interface itself.
UI_ICONS = [
    "search", "plus", "minus", "pencil", "trash-2", "archive-restore", "download", "upload", "sun", "moon", "palette",
    "user", "users", "log-out", "settings", "history", "map-pin", "layers", "chevron-down", "chevron-right",
    "chevron-left", "arrow-up", "arrow-down", "x", "check", "triangle-alert", "info", "database-backup", "file-text",
    "image", "arrow-right-left", "shield-check", "key-round", "circle-alert",
    "qr-code", "package-plus", "package-minus", "blocks", "clipboard-check", "printer", "smartphone",
    "hand-helping", "undo-2", "share-2", "mail", "copy",
    "tag", "file-check", "list-filter",
]
