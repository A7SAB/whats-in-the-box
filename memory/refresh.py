"""Rebuild the notes in memory/code from the source code.

    python memory/refresh.py          from the folder of the repository

It needs Python 3.10 or newer and nothing else. It reads src/ without running it, and
replaces only notes that it made itself. The other notes are written by hand.
"""
import ast
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
OUT = HERE / "code"
MARK = "generated: true"
APPS = ["core", "accounts", "audit", "inventory", "documents", "config"]
OVERVIEWS = ["Addresses", "Capabilities", "Audit actions", "Templates", "Migrations", "Ready-made packs"]
FIELDS = {"ForeignKey", "ManyToManyField", "OneToOneField"}


def link(note, text=None):
    return f"[{text or note}]({quote(note)}.md)"


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(head, rows):
    if not rows:
        return "None.\n"
    lines = [f"| {' | '.join(head)} |", "|" + " --- |" * len(head)]
    return "\n".join(lines + [f"| {' | '.join(cell(c) for c in row)} |" for row in rows]) + "\n"


def first_line(node):
    text = ast.get_docstring(node) or ""
    return " ".join(text.split("\n\n")[0].split())


def signature(node):
    if isinstance(node, ast.ClassDef):
        bases = ", ".join(ast.unparse(b) for b in node.bases)
        return f"class {node.name}({bases})" if bases else f"class {node.name}"
    return f"{node.name}({ast.unparse(node.args)})"


class Module:
    def __init__(self, path):
        self.path = path
        self.name = ".".join(path.relative_to(SRC).with_suffix("").parts)
        self.text = path.read_text(encoding="utf-8")
        self.tree = ast.parse(self.text)
        self.package = self.name.rpartition(".")[0]
        self.doc = ast.get_docstring(self.tree) or ""
        self.defs = [n for n in self.tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        self.aliases, self.members = {}, {}  # local name: module, and local name: (module, name)

    def resolve(self, modules):
        """Which modules this one imports, also inside functions."""
        self.uses = set()
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in modules:
                        self.uses.add(alias.name)
                        self.aliases[alias.asname or alias.name] = alias.name
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    package = self.package.split(".") if self.package else []
                    package = package[:len(package) - node.level + 1]
                    base = ".".join([*package, *([base] if base else [])])
                for alias in node.names:
                    local = alias.asname or alias.name
                    if f"{base}.{alias.name}" in modules:
                        self.uses.add(f"{base}.{alias.name}")
                        self.aliases[local] = f"{base}.{alias.name}"
                    elif base in modules:
                        self.uses.add(base)
                        self.members[local] = (base, alias.name)
        self.uses.discard(self.name)

    def references(self):
        """(module, name) for everything of another module that is used here."""
        found = set()
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in self.aliases:
                found.add((self.aliases[node.value.id], node.attr))
            elif isinstance(node, ast.Name) and node.id in self.members:
                found.add(self.members[node.id])
        return found


def note(name, kind, body, **facts):
    front = "\n".join(["---", MARK, f"kind: {kind}", *(f"{k}: {v}" for k, v in facts.items()), f"tags: [code/{kind}]", "---"])
    (OUT / f"{name}.md").write_text(f"{front}\n\n# {name}\n\n{body.strip()}\n", encoding="utf-8", newline="\n")


def read_modules():
    paths = [p for p in SRC.rglob("*.py") if p.name not in ("__init__.py", "manage.py") and "migrations" not in p.parts]
    modules = {m.name: m for m in map(Module, sorted(paths))}
    for module in modules.values():
        module.resolve(modules)
    return modules


def worth_a_note(modules):
    """Not the ones that only register something. Addresses has what is in the urls files."""
    return {name: m for name, m in modules.items() if name.split(".")[-1] not in ("apps", "urls", "wsgi")}


def module_notes(modules, tables):
    used_by, callers = defaultdict(set), defaultdict(set)
    for module in modules.values():
        for other in module.uses:
            used_by[other].add(module.name)
        for target in module.references():
            callers[target].add(module.name)
    for module in modules.values():
        test = module.name.startswith("tests.")
        body = [module.doc or f"No description in the file. {len(module.defs)} functions and classes."]
        body.append(f"\nFile: `{module.path.relative_to(ROOT).as_posix()}`, {len(module.text.splitlines())} lines.")
        if test:
            for node in (n for n in module.defs if isinstance(n, ast.ClassDef)):
                checks = [n.name for n in node.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]
                body.append(f"\n## {node.name}\n\n{first_line(node)}\n")
                body += [f"- {name.removeprefix('test_').replace('_', ' ')}" for name in checks]
        else:
            body.append("\n## What is in it\n")
            rows = []
            for node in module.defs:
                if node.name.startswith("_"):
                    continue
                where = sorted(n for n in callers[module.name, node.name] if not n.startswith("tests."))
                name = f"`{signature(node)}`"
                if (module.name, node.name) in tables:
                    name = link(f"Table {node.name}", f"class {node.name}")
                rows.append((name, first_line(node), ", ".join(link(n) for n in where), node.lineno))
            body.append(table(["Name", "What it does", "Used by", "Line"], rows))
            private = [f"`{n.name}`" for n in module.defs if n.name.startswith("_")]
            if private:
                body.append(f"Only used inside: {', '.join(private)}.\n")
        body.append("\n## Connections\n")
        body.append("- **Uses:** " + (", ".join(link(n) for n in sorted(module.uses)) or "nothing else in the project"))
        plain = sorted(n for n in used_by[module.name] if not n.startswith("tests."))
        tests = sorted(n for n in used_by[module.name] if n.startswith("tests."))
        if plain:
            body.append("- **Used by:** " + ", ".join(link(n) for n in plain))
        if tests:
            body.append("- **Tests that touch it:** " + ", ".join(link(n) for n in tests))
        note(module.name, "test" if test else "module", "\n".join(body), app=module.name.split(".")[0])


def read_tables(modules):
    """{(module, class): [(field, type, target, detail)]} for everything that is a database table."""
    tables = {}
    for name, module in modules.items():
        if not name.endswith(".models"):
            continue
        for node in module.defs:
            if not isinstance(node, ast.ClassDef) or not any(
                    ast.unparse(b) in ("models.Model", "AbstractBaseUser") for b in node.bases):
                continue
            fields = []
            for item in node.body:
                if not (isinstance(item, ast.Assign) and isinstance(item.value, ast.Call)):
                    continue
                kind = ast.unparse(item.value.func).removeprefix("models.")
                if not (kind.endswith("Field") or kind in FIELDS):
                    continue
                target = ""
                if kind in FIELDS:
                    target = ast.unparse(item.value.args[0]).strip("'\"").split(".")[-1]
                    target = "User" if target == "AUTH_USER_MODEL" else target
                keep = ("unique", "blank", "null", "default", "on_delete", "max_length")
                detail = [ast.unparse(k).removeprefix("on_delete=models.") for k in item.value.keywords if k.arg in keep]
                fields.append((item.targets[0].id, kind, target, ", ".join(detail)))
            tables[name, node.name] = fields
    return tables


def table_notes(modules, tables):
    known = {name for _, name in tables}
    pointing = defaultdict(set)
    for (_, name), fields in tables.items():
        for field, _, target, _ in fields:
            if target in known:
                pointing[target].add((name, field))
    for (module, name), fields in tables.items():
        node = next(n for n in modules[module].defs if n.name == name)
        rows = [(f"`{f}`", kind, link(f"Table {to}", to) if to in known else to, f"`{detail}`" if detail else "")
                for f, kind, to, detail in fields]
        body = [ast.get_docstring(node) or "", f"\nDefined in {link(module)}, line {node.lineno}.\n", "## Fields\n",
                table(["Field", "Type", "Points to", "Details"], rows)]
        extra = [n for n in node.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("__")]
        if extra:
            body += ["## Properties and methods\n", *(f"- `{n.name}`: {first_line(n) or 'see the code'}" for n in extra), ""]
        if pointing[name]:
            body += ["## Tables that point here\n",
                     *(f"- {link(f'Table {n}', n)}, through `{f}`" for n, f in sorted(pointing[name]))]
        note(f"Table {name}", "table", "\n".join(body), app=module.split(".")[0])


def constants(module, name):
    for node in module.tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == name:
            return node.value
    raise SystemExit(f"{module.name} no longer has {name}; update refresh.py")


def address_note(modules):
    access = modules["tests.test_access"]
    public, everyone = (ast.literal_eval(constants(access, n)) for n in ("PUBLIC", "EVERYONE"))
    restricted = ast.literal_eval(constants(access, "RESTRICTED"))
    words = {"": "Administrators", "m": "Managers", "sm": "Standard users and managers", "s": "Standard users"}
    body = ["Every page and button of the application. Administrators may use all of them. "
            f"Who else may comes from the lists in {link('tests.test_access')}. A test compares those with the code.\n"]
    for app in APPS[:-1]:
        rows = []
        for node in ast.walk(modules[f"{app}.urls"].tree):
            if not (isinstance(node, ast.Call) and getattr(node.func, "id", "") == "path" and len(node.args) == 2):
                continue
            view, name = node.args[1], ast.literal_eval(node.keywords[0].value)
            who = "Without signing in" if name in public else "Everybody signed in" if name in everyone \
                else words[restricted[name]]
            if name in public and name in everyone:  # two addresses share the name “logo”
                who = "Without signing in" if app == "core" else "Everybody signed in"
            source = f"{app}.{view.value.id}"
            address = f"`/{ast.literal_eval(node.args[0])}`"
            rows.append((node.lineno, address, f"`{name}`", f"{link(source)} `{view.attr}`", who))
        body += [f"## {app}\n", table(["Address", "Name", "View", "Who"], [r[1:] for r in sorted(rows)])]
    note("Addresses", "overview", "\n".join(body))


def capability_note(modules):
    module = modules["accounts.capabilities"]
    where = defaultdict(set)
    listed = ast.literal_eval(constants(module, "CAPABILITIES"))
    codes = {code for code, _, _ in listed}
    for other in modules.values():
        if other is module or other.name.startswith("tests."):
            continue
        for node in ast.walk(other.tree):
            if isinstance(node, ast.Constant) and node.value in codes:
                where[node.value].add(other.name)
    rows = [(f"`{code}`", area, label, ", ".join(link(n) for n in sorted(where[code]))) for code, area, label in listed]
    note("Capabilities", "overview", f"Everything that a person can be allowed to do, from {link(module.name)}. "
         "Looking and searching need none of them.\n\n" + table(["Code", "Area", "What it allows", "Checked in"], rows))


def action_note(modules):
    module = modules["audit.log"]
    actions = ast.literal_eval(constants(module, "ACTIONS"))
    where = defaultdict(set)
    for other in modules.values():
        if other is module or other.name.startswith("tests."):
            continue
        for node in ast.walk(other.tree):
            if isinstance(node, ast.Constant) and node.value in actions:
                where[node.value].add(other.name)
    rows = [(f"`{code}`", label, ", ".join(link(n) for n in sorted(where[code]))) for code, label in actions.items()]
    note("Audit actions", "overview", f"Every kind of entry in the audit log, from {link(module.name)}. An empty last column "
         "means that the code puts the name together, such as `category.created`, or that only an older version wrote it.\n\n"
         + table(["Code", "On screen", "Written by"], rows))


def template_note(modules):
    folder = SRC / "templates"
    used = defaultdict(set)
    for module in modules.values():
        for name in re.findall(r"[\"']([\w/]+\.html)[\"']", module.text):
            used[name].add(module.name)
    rows = []
    for path in sorted(folder.rglob("*.html")):
        name, text = path.relative_to(folder).as_posix(), path.read_text(encoding="utf-8")
        base = re.search(r"{% extends [\"']([^\"']+)", text)
        parts = sorted(set(re.findall(r"{% include [\"']([^\"']+)", text)))
        rows.append((f"`{name}`", f"`{base[1]}`" if base else "", ", ".join(f"`{p}`" for p in parts),
                     ", ".join(link(n) for n in sorted(used[name]))))
    note("Templates", "overview", "The pages, in `src/templates`. `pdf/` holds the layouts of printed documents.\n\n"
         + table(["Template", "Inside", "Includes", "Used by"], rows))


def migration_note():
    body = ["Changes to the database, in the order in which they run. They run by themselves when the application starts.\n"]
    for app in APPS[:-1]:
        rows = []
        for path in sorted((SRC / app / "migrations").glob("0*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            kinds = sorted({n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call)
                            and isinstance(n.func, ast.Attribute) and getattr(n.func.value, "id", "") == "migrations"})
            rows.append((f"`{path.stem}`", first_line(tree), ", ".join(kinds)))
        body += [f"## {app}\n", table(["Migration", "Why", "Operations"], rows)]
    note("Migrations", "overview", "\n".join(body))


def pack_note():
    import json
    rows = []
    for path in sorted((SRC / "inventory" / "ready_packs").glob("*.json")):
        pack = json.loads(path.read_text(encoding="utf-8"))
        rows.append((pack["name"], f"`{path.name}`", pack.get("description", ""),
                     *(len(pack.get(k, [])) for k in ("categories", "groups", "models", "locations"))))
    note("Ready-made packs", "overview", "The packs that come with the application, in `src/inventory/ready_packs`. "
         f"{link('inventory.packs')} reads them.\n\n"
         + table(["Pack", "File", "For", "Categories", "Groups", "Models", "Locations"], rows))


def index_note(modules, tables):
    try:
        commit = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%h, %cs"], capture_output=True,  # noqa: S607
                                text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    version = ast.literal_eval(constants(modules["config.settings"], "APP_VERSION"))
    body = [f"Made from version **{version}**, commit {commit}. Run `python memory/refresh.py` after the code changes.\n",
            "## Overviews\n",
            *(f"- {link(n)}" for n in OVERVIEWS)]
    for app in APPS:
        body.append(f"\n## {app}\n")
        body += [f"- {link(m.name)}: {first_line(m.tree) or 'no description in the file'}"
                 for m in modules.values() if m.name.split(".")[0] == app]
        own = [name for module, name in tables if module.split(".")[0] == app]
        if own:
            body.append("- Tables: " + ", ".join(link(f"Table {n}", n) for n in own))
    body += ["\n## Tests\n", *(f"- {link(m.name)}" for m in modules.values() if m.name.startswith("tests."))]
    note("Code index", "overview", "\n".join(body), version=version)


def main():
    if not SRC.is_dir():
        raise SystemExit("There is no src folder next to memory. Run this inside the repository.")
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.md"):
        if MARK in old.read_text(encoding="utf-8")[:200]:
            old.unlink()
    modules = read_modules()
    tables = read_tables(modules)
    module_notes(worth_a_note(modules), tables)
    table_notes(modules, tables)
    address_note(modules)
    capability_note(worth_a_note(modules))
    action_note(worth_a_note(modules))
    template_note(modules)
    migration_note()
    pack_note()
    index_note(worth_a_note(modules), tables)
    print(f"{len(list(OUT.glob('*.md')))} notes in {OUT}")


if __name__ == "__main__":
    main()
