"""The administrative command line, normally started through ./inventoryctl.

It is a thin layer: every change goes through the same service functions as the
browser, so validation, permissions and the audit log are identical.
Passwords are typed at a prompt or read from standard input, never taken as an
argument, because arguments show up in process lists and shell history.
"""
import getpass
import shutil
import sys
from datetime import date
from pathlib import Path

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError, transaction
from django.utils import timezone

from accounts import services as accounts
from accounts.backends import find_user
from accounts.capabilities import ADMINISTRATOR, CAPABILITIES
from accounts.models import Role, User
from audit.log import record
from core import archives, backups, health
from core.actor import Actor
from core.models import BackupJob, SiteSettings
from inventory import csv_io
from inventory import services as inventory
from inventory.models import Category, Group, Item, Location
from inventory.search import find_items, sort_items


def describe(exc):
    if hasattr(exc, "error_dict"):
        return "\n".join(f"{field}: {m}" if field != "__all__" else m
                         for field, messages in exc.message_dict.items() for m in messages)
    return "\n".join(exc.messages)


class Command(BaseCommand):
    help = "Administer Branch Inventory."

    # --- Arguments ---------------------------------------------------------

    def add_arguments(self, parser):
        areas = parser.add_subparsers(dest="area", required=True, metavar="COMMAND")

        admin = areas.add_parser("create-admin", help="Create an administrator account")
        admin.add_argument("username")
        self._person(admin)
        self._password(admin)

        user = areas.add_parser("user", help="Manage users").add_subparsers(dest="verb", required=True)
        user.add_parser("list", help="List users")
        new = user.add_parser("create", help="Create a user")
        new.add_argument("username")
        new.add_argument("--role", default="standard-user", help="Role short name (see: role list)")
        self._person(new)
        self._password(new)
        edit = user.add_parser("edit", help="Change a user's name, email or username")
        edit.add_argument("username")
        edit.add_argument("--rename", metavar="NEW_USERNAME")
        self._person(edit)
        role = user.add_parser("set-role", help="Assign a role")
        role.add_argument("username")
        role.add_argument("role")
        for verb, text in (("grant", "Give one extra permission"), ("revoke", "Take back an extra permission")):
            grant = user.add_parser(verb, help=text)
            grant.add_argument("username")
            grant.add_argument("permission", choices=[c for c, _, _ in CAPABILITIES], metavar="PERMISSION")
        for verb, text in (("activate", "Let a user sign in again"),
                           ("deactivate", "Block a user and end their sessions"),
                           ("reset-2fa", "Turn off two-step sign-in, for example after losing a phone")):
            user.add_parser(verb, help=text).add_argument("username")
        password = user.add_parser("reset-password", help="Set a temporary password")
        password.add_argument("username")
        self._password(password)

        areas.add_parser("role", help="List roles").add_subparsers(dest="verb", required=True) \
             .add_parser("list", help="List roles and permissions")

        item = areas.add_parser("item", help="Manage inventory records").add_subparsers(dest="verb", required=True)
        listing = item.add_parser("list", help="Search items")
        listing.add_argument("text", nargs="*")
        listing.add_argument("--limit", type=int, default=50)
        item.add_parser("show", help="Show one item").add_argument("id", type=int)
        add = item.add_parser("add", help="Add an item")
        self._item(add, required=True)
        add.add_argument("--quantity", type=int, default=0)
        add.add_argument("--room", required=True)
        self._inside(add)
        # Not “version”: a command has an option of that name already.
        add.add_argument("--variant", metavar="VERSION", help="Which version, for example \"Color: Green\"")
        add.add_argument("--condition", help="One of the condition labels of the model")
        add.add_argument("--batch")
        add.add_argument("--expires", type=date.fromisoformat, metavar="YYYY-MM-DD")
        change = item.add_parser("edit", help="Change an item's details")
        change.add_argument("id", type=int)
        self._item(change, required=False)
        stock = item.add_parser("stock", help="Add to or take from stock, for example: item stock 12 --change -2")
        stock.add_argument("id", type=int)
        stock.add_argument("--change", type=int, required=True)
        stock.add_argument("--room", help="Needed when the item is in more than one place")
        self._inside(stock)
        stock.add_argument("--note", default="")
        state = item.add_parser("condition", help="Say how an item is now, for example: item condition 12 \"Running low\"")
        state.add_argument("id", type=int)
        state.add_argument("label")
        state.add_argument("--quantity", type=int, help="Only this many of them")
        state.add_argument("--room", help="Needed when they are in more than one place")
        self._inside(state)
        for verb in ("archive", "restore", "delete"):
            action = item.add_parser(verb, help=f"{verb.capitalize()} an item")
            action.add_argument("id", type=int)
            if verb == "delete":
                self._yes(action)

        place = areas.add_parser("location", help="Manage locations, boxes and drawers") \
            .add_subparsers(dest="verb", required=True)
        place.add_parser("list", help="List locations with their numbers")
        spot = place.add_parser("add", help="Add a location")
        spot.add_argument("--room", required=True)
        self._inside(spot)
        spot.add_argument("--kind", choices=Location.Kind.values, default="place")
        boxes = place.add_parser("add-boxes", help="Add several numbered boxes, drawers or shelves")
        boxes.add_argument("--room", required=True)
        boxes.add_argument("--count", type=int, default=1)
        boxes.add_argument("--kind", choices=["box", "drawer", "shelf"], default="box")
        boxes.add_argument("--cabinet", default="", help="The cabinet, rack or shelf they are in")

        load = areas.add_parser("import-csv", help="Import inventory from CSV")
        load.add_argument("file", help="Path to the file, or - for standard input")
        load.add_argument("--check", action="store_true", help="Report problems without changing anything")
        load.add_argument("--create-missing", action="store_true",
                          help="Create what is unknown: categories, groups, locations, versions and so on")
        save = areas.add_parser("export-csv", help="Export inventory to CSV")
        save.add_argument("file", nargs="?", default="-", help="Path to write, or - for standard output")

        backup = areas.add_parser("backup", help="Manage backups").add_subparsers(dest="verb", required=True)
        backup.add_parser("create", help="Back up the database and all files now")
        backup.add_parser("list", help="List backups")
        backup.add_parser("verify", help="Check a backup for damage").add_argument("name")
        backup.add_parser("inventory", help="Save only the inventory, with pictures and a spreadsheet, to the backups folder")
        config = backup.add_parser("config", help="Save only users, roles and settings, encrypted, to the backups folder")
        config.add_argument("--passphrase-stdin", action="store_true", help="Read the passphrase from standard input")
        for part, text in (("restore-inventory", "Replace only the inventory"),
                           ("restore-config", "Replace only users, roles and settings")):
            piece = areas.add_parser(part, help=text)
            piece.add_argument("name", help="Name of a file in the backups folder")
            if part == "restore-config":
                piece.add_argument("--passphrase-stdin", action="store_true", help="Read it from standard input")
            self._yes(piece)
        site = areas.add_parser("site-name", help="Show or change the name at the top left")
        site.add_argument("name", nargs="?")
        restore = areas.add_parser("restore", help="Replace everything with a backup")
        restore.add_argument("name", help="Name of a file in the backups folder")
        self._yes(restore)

        areas.add_parser("migrate", help="Apply database migrations")
        areas.add_parser("health", help="Check application health and status")

    @staticmethod
    def _person(parser):
        parser.add_argument("--name", dest="full_name")
        parser.add_argument("--email")

    @staticmethod
    def _password(parser):
        parser.add_argument("--password-stdin", action="store_true", help="Read the password from standard input")

    @staticmethod
    def _inside(parser):
        parser.add_argument("--cabinet", default="", help="The cabinet, rack or shelf that it is in")
        parser.add_argument("--spot", default="", help="The box, drawer, shelf or cabinet itself")

    @staticmethod
    def _yes(parser):
        parser.add_argument("--yes", action="store_true", help="Don't ask for confirmation")

    @staticmethod
    def _item(parser, required):
        parser.add_argument("--name", required=required)
        parser.add_argument("--category", required=required)
        parser.add_argument("--group", action="append", help="Repeat it for more groups; --group \"\" means none")
        for name in ("description", "unit", "manufacturer", "model-number", "part-number", "serial-number", "notes"):
            parser.add_argument(f"--{name}")
        parser.add_argument("--low-stock-at", type=int)

    # --- Running -----------------------------------------------------------

    def handle(self, *args, **options):
        self.actor = Actor.cli()
        name = "_".join(filter(None, [options["area"], options.get("verb")])).replace("-", "_")
        try:
            getattr(self, f"do_{name}")(options)
        except ValidationError as exc:
            raise CommandError(describe(exc)) from exc
        except PermissionDenied as exc:
            raise CommandError(str(exc)) from exc
        except backups.BackupError as exc:
            raise CommandError(str(exc)) from exc
        except OperationalError as exc:
            raise CommandError("Can't reach the database. Is the db service running?") from exc
        except OSError as exc:
            raise CommandError(f"{exc.filename}: {exc.strerror}") from exc

    def say(self, text):
        self.stdout.write(text)

    def table(self, headings, rows):
        rows = [[str(cell) for cell in row] for row in rows]
        widths = [max(len(r[i]) for r in [headings, *rows]) for i in range(len(headings))]
        for row in [headings, *rows]:
            self.say("  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True)).rstrip())

    def read_password(self, options):
        if options["password_stdin"]:
            return sys.stdin.readline().rstrip("\r\n")
        if not sys.stdin.isatty():
            raise CommandError("No terminal to ask for a password. Use --password-stdin.")
        password = getpass.getpass("Password: ")
        if getpass.getpass("Password again: ") != password:
            raise CommandError("The passwords don't match.")
        return password

    def confirm(self, options, question, expected):
        if options["yes"]:
            return
        if input(f"{question}\nType {expected} to continue: ").strip() != expected:
            raise CommandError("Cancelled. Nothing was changed.")

    # --- Users -------------------------------------------------------------

    def user(self, options):
        user = find_user(options["username"])
        if user is None:
            raise CommandError(f"There is no user called {options['username']}.")
        return user

    def role(self, slug):
        role = Role.objects.filter(slug=slug).first()
        if role is None:
            known = ", ".join(Role.objects.values_list("slug", flat=True))
            raise CommandError(f"There is no role called {slug}. Choose from: {known}")
        return role

    def _create(self, options, slug, must_change):
        user = accounts.create_user(
            self.actor, username=options["username"], role=self.role(slug), password=self.read_password(options),
            full_name=options["full_name"] or "", email=options["email"] or "", must_change_password=must_change)
        self.say(f"Created {user} ({user.role}).")

    def do_create_admin(self, options):
        self._create(options, ADMINISTRATOR, must_change=False)

    def do_user_create(self, options):
        self._create(options, options["role"], must_change=True)

    def do_user_list(self, options):
        self.table(["USERNAME", "ROLE", "ACTIVE", "TWO-STEP", "NAME"], [
            [u.username, u.role.slug, "yes" if u.is_active else "no", "on" if u.totp_enabled else "off", u.full_name]
            for u in User.objects.select_related("role")])

    def do_user_edit(self, options):
        values = {k: options[k] for k in ("full_name", "email") if options[k] is not None}
        if options["rename"]:
            values["username"] = options["rename"]
        if not values:
            raise CommandError("Nothing to change. Use --name, --email or --rename.")
        self.say(f"Saved {accounts.update_user(self.actor, self.user(options), **values)}.")

    def do_user_set_role(self, options):
        user = accounts.update_user(self.actor, self.user(options), role=self.role(options["role"]))
        self.say(f"{user} is now {user.role}.")

    def _extra(self, options, change):
        user = self.user(options)
        extra = set(user.extra_capabilities.values_list("code", flat=True))
        getattr(extra, change)(options["permission"])
        accounts.update_user(self.actor, user, extra=extra)
        self.say(f"Extra permissions for {user}: {', '.join(sorted(extra)) or 'none'}")

    def do_user_grant(self, options):
        self._extra(options, "add")

    def do_user_revoke(self, options):
        self._extra(options, "discard")

    def do_user_activate(self, options):
        self.say(f"{accounts.set_active(self.actor, self.user(options), True)} can sign in again.")

    def do_user_deactivate(self, options):
        self.say(f"{accounts.set_active(self.actor, self.user(options), False)} can no longer sign in.")

    def do_user_reset_2fa(self, options):
        self.say(f"Two-step sign-in is off for {accounts.reset_two_factor(self.actor, self.user(options))}.")

    def do_user_reset_password(self, options):
        user = accounts.reset_password(self.actor, self.user(options), self.read_password(options))
        self.say(f"Temporary password set for {user}. They choose a new one at the next sign-in.")

    def do_role_list(self, options):
        self.table(["ROLE", "USERS", "PERMISSIONS"], [
            [r.slug, r.users.count(), ", ".join(sorted(r.codes)) or "view and search only"] for r in Role.objects.all()])

    # --- Items -------------------------------------------------------------

    def item(self, options):
        item = Item.objects.with_totals().with_product().filter(pk=options["id"]).first()
        if item is None:
            raise CommandError(f"There is no item with number {options['id']}.")
        return item

    def category(self, name):
        category = Category.objects.filter(name__iexact=name).first()
        if category is None:
            raise CommandError(f"There is no category {name}.")
        return category

    def groups(self, names):
        found = {group.name.lower(): group for group in Group.objects.all()}
        for name in filter(None, names):
            if name.lower() not in found:
                raise CommandError(f"There is no group {name}.")
        return [found[name.lower()] for name in names if name]

    def location(self, options):
        path = Location.tidy(options["room"], options["cabinet"], options["spot"])
        location = Location.objects.filter(
            room__iexact=path[0], cabinet__iexact=path[1], spot__iexact=path[2]).first()
        if location is None:
            raise CommandError(f"There is no location {', '.join(filter(None, path))}.")
        return location

    def _details(self, options):
        names = ("name", "description", "unit", "manufacturer", "model_number", "part_number", "serial_number",
                 "notes", "low_stock_at")
        values = {k: options[k] for k in names if options[k] is not None}
        if options["category"]:
            values["category"] = self.category(options["category"])
        if options["group"] is not None:
            values["groups"] = self.groups(options["group"])
        return values

    def do_item_list(self, options):
        text = " ".join(options["text"])
        items = sort_items(find_items(text=text), text).prefetch_related("stock__location")
        shown = items[:max(1, options["limit"])]
        self.table(["ID", "ITEM", "CATEGORY", "SERIAL", "QTY", "WHERE"], [
            [i.pk, i, i.category, i.serial_number, f"{i.total} {i.unit}",
             "; ".join(f"{s.location} ({s.quantity})" for s in i.stock.all())]
            for i in shown])
        self.say(f"{items.count()} items")

    def do_item_show(self, options):
        item = self.item(options)
        rows = [("Name", item), ("Category", item.category), ("Quantity", f"{item.total} {item.unit}")]
        rows += [(name, value) for name, value in (
            ("Version", item.variant), ("Condition", (item.condition_label or {}).get("name")), ("Batch", item.batch),
            ("Expires on", item.expires)) if value]
        if names := ", ".join(str(g) for g in item.groups.all()):
            rows.append(("Groups", names))
        rows += [("Location", f"{s.location}: {s.quantity}") for s in item.stock.select_related("location")]
        if item.product.description:
            rows.append(("Model", item.product.description))
        rows += [(own.label, own.shown) for own in item.product.own_attributes("item") if own.value]
        rows += [(field.label, value) for field, value in item.shown_details()]
        for field in ("description", "manufacturer", "model_number", "part_number", "serial_number", "notes"):
            if getattr(item, field):
                rows.append((field.replace("_", " ").capitalize(), getattr(item, field)))
        rows.append(("Last modified", f"{item.updated_at:%Y-%m-%d %H:%M} UTC"))
        self.table(["FIELD", "VALUE"], rows)

    def do_item_add(self, options):
        place, values = self.location(options), self._details(options)
        with transaction.atomic():
            product = inventory.product_for(self.actor, values)
            serial = values.pop("serial_number", "")
            values["description"] = values.pop("about", "")
            values.update({k: options[k] for k in ("batch", "expires") if options[k]})
            if options["variant"]:
                values["variant"] = csv_io.find_version(self.actor, product, options["variant"])
            if options["condition"]:
                values["condition"] = self.condition(product, options["condition"])
            made = inventory.add_items(self.actor, product, stock=[(place, options["quantity"])],
                                       serials=[serial] if serial else [], **values)
        for item in made:
            self.say(f"Added {item} with number {item.pk}.")
        if not made:
            self.say(f"Added the model {product}. None are in stock yet.")

    def do_item_edit(self, options):
        item, values = self.item(options), self._details(options)
        if not values:
            raise CommandError("Nothing to change. See: item edit --help")
        if "description" in values and not item.product.items.exclude(pk=item.pk).exists():
            # The only one of its model, so this says something about the model.
            item.product = inventory.update_product(self.actor, item.product, description=values.pop("description"))
        self.say(f"Saved {inventory.update_item(self.actor, item, **values)}.")

    def do_item_stock(self, options):
        item = self.item(options)
        if options["room"]:
            location = self.location(options)
        else:
            places = list(item.stock.select_related("location"))
            if len(places) != 1:
                raise CommandError("Say which location with --room, --cabinet and --spot.")
            location = places[0].location
        now = inventory.adjust_stock(self.actor, item, location, options["change"], options["note"])
        self.say(f"{item}: now {now} at {location}.")

    def condition(self, product, name):
        found = next((c["id"] for c in product.conditions if c["name"].casefold() == name.casefold()), None)
        if found is None:
            known = ", ".join(c["name"] for c in product.conditions) or "none yet"
            raise CommandError(f"{product} has no condition label {name}. It has: {known}")
        return found

    def do_item_condition(self, options):
        item = self.item(options)
        location = self.location(options) if options["room"] else None
        now = inventory.set_condition(self.actor, item, self.condition(item.product, options["label"]),
                                      options["quantity"], location)
        self.say(f"{now} (number {now.pk}): {now.condition_label['name']}.")

    def do_item_archive(self, options):
        self.say(f"Archived {inventory.set_item_archived(self.actor, self.item(options), True)}.")

    def do_item_restore(self, options):
        self.say(f"Restored {inventory.set_item_archived(self.actor, self.item(options), False)}.")

    def do_item_delete(self, options):
        item = self.item(options)
        self.confirm(options, f"This permanently deletes “{item}” and its files.", str(item.pk))
        inventory.delete_item(self.actor, item)
        self.say(f"Deleted {item}.")

    # --- Locations ---------------------------------------------------------

    def do_location_list(self, options):
        self.table(["NUMBER", "KIND", "LOCATION"], [[p.pk, p.kind, p] for p in Location.objects.active()])

    def do_location_add(self, options):
        place = inventory.save_entry(self.actor, Location, kind=options["kind"], room=options["room"],
                                     cabinet=options["cabinet"], spot=options["spot"])
        self.say(f"Added {place} with number {place.pk}.")

    def do_location_add_boxes(self, options):
        made = inventory.add_numbered(self.actor, options["kind"], options["room"], options["count"],
                                      options["cabinet"])
        self.say(f"Added numbers {made[0].pk} to {made[-1].pk}. Print their labels under Administration, Locations.")

    # --- CSV ---------------------------------------------------------------

    def do_import_csv(self, options):
        data = sys.stdin.buffer.read() if options["file"] == "-" else Path(options["file"]).read_bytes()
        result = csv_io.import_csv(self.actor, csv_io.read_text(data), dry_run=options["check"],
                                   create_missing=options["create_missing"])
        counts = f"{result['rows']} rows: {result['created']} added, {result['updated']} updated, " \
                 f"{result['unchanged']} unchanged"
        self.say(f"No problems found. Importing would give {counts}." if options["check"] else f"Imported {counts}.")

    def do_export_csv(self, options):
        if options["file"] == "-":
            csv_io.export_csv(self.actor, self.stdout._out)
            return
        with open(options["file"], "w", encoding="utf-8-sig", newline="") as stream:
            count = csv_io.export_csv(self.actor, stream)
        self.say(f"Exported {count} items to {options['file']}.")

    # --- Backups, migrations, health ----------------------------------------

    def backup_path(self, name):
        path = backups.find_backup(Path(name).name)
        if path is None:
            raise CommandError(f"There is no backup called {name}. See: backup list")
        return path

    def do_backup_create(self, options):
        self.say(f"Backup written: {backups.create_backup(self.actor, BackupJob.Trigger.CLI).name}")

    def do_backup_list(self, options):
        self.table(["NAME", "MADE", "MB"], [
            [b["name"], f"{b['made']:%Y-%m-%d %H:%M}", f"{b['size'] / 1048576:.1f}"] for b in backups.list_backups()])

    def do_backup_verify(self, options):
        manifest = backups.verify(self.backup_path(options["name"]))
        self.say(f"The backup is complete and undamaged: {len(manifest['files']) - 1} attachments, "
                 f"made by version {manifest['app_version']}.")

    def passphrase(self, options, repeat=False):
        if options["passphrase_stdin"]:
            return sys.stdin.readline().rstrip("\r\n")
        if not sys.stdin.isatty():
            raise CommandError("No terminal to ask for the passphrase. Use --passphrase-stdin.")
        value = getpass.getpass("Passphrase: ")
        if repeat and getpass.getpass("Passphrase again: ") != value:
            raise CommandError("The passphrases don't match.")
        return value

    def part_path(self, name):
        path = backups.root() / Path(name).name
        if not path.is_file():
            raise CommandError(f"There is no file called {name} in the backups folder.")
        return path

    def do_backup_inventory(self, options):
        source = archives.export_inventory(self.actor)
        target = backups.root() / f"inventory-only-{timezone.localtime():%Y%m%d-%H%M%S}.zip"
        try:
            shutil.copyfile(source, target)
            target.chmod(0o640)
        finally:
            source.unlink(missing_ok=True)
        self.say(f"Inventory saved: {target.name}")

    def do_backup_config(self, options):
        data = archives.export_config(self.actor, self.passphrase(options, repeat=True))
        target = backups.root() / f"server-{timezone.localtime():%Y%m%d-%H%M%S}.config"
        target.write_bytes(data)
        target.chmod(0o640)
        self.say(f"Configuration saved: {target.name}")

    def do_restore_inventory(self, options):
        path = self.part_path(options["name"])
        manifest, _ = archives.read_inventory(path)
        self.confirm(options, f"This replaces the inventory with {archives.describe_inventory(manifest)}.\n"
                              "Users and settings stay as they are. A full backup is saved first.", "restore")
        safety = backups.create_backup(self.actor, BackupJob.Trigger.RESTORE)
        archives.restore_inventory(self.actor, path)
        self.say(f"Restored the inventory. The previous state is in {safety.name}.")

    def do_restore_config(self, options):
        path = self.part_path(options["name"])
        content = archives.read_config(path.read_bytes(), self.passphrase(options))
        self.confirm(options, f"This replaces users, roles and settings with {archives.describe_config(content)}.\n"
                              "Accounts that aren't in the backup are deactivated. The inventory stays as it is.\n"
                              "A full backup is saved first.", "restore")
        safety = backups.create_backup(self.actor, BackupJob.Trigger.RESTORE)
        archives.restore_config(self.actor, content)
        self.say(f"Restored the configuration. The previous state is in {safety.name}.")

    def do_site_name(self, options):
        site = SiteSettings.load()
        if options["name"]:
            before, site.site_name = site.site_name, options["name"].strip()
            site.full_clean()
            with transaction.atomic():
                site.save(update_fields=["site_name"])
                record(self.actor, "settings.updated", site, {"site_name": [before, site.site_name]})
        self.say(site.site_name)

    def do_restore(self, options):
        path = self.backup_path(options["name"])
        self.confirm(options, "This replaces the current inventory, users, audit log and files with the backup.\n"
                              "The current state is saved as a new backup first.", "restore")
        safety = backups.restore(self.actor, path)
        self.say(f"Restored {path.name}. Everyone has been signed out.")
        if safety:
            self.say(f"The previous state is in {safety.name}.")

    def do_migrate(self, options):
        call_command("migrate", interactive=False, stdout=self.stdout)

    def do_health(self, options):
        results = health.check()
        marks = {"ok": "OK", "warning": "WARN", "error": "FAIL"}
        self.table(["STATUS", "CHECK", "DETAIL"], [[marks[s], n, d] for n, s, d in results])
        if any(status == "error" for _, status, _ in results):
            raise CommandError("Something needs attention.")
