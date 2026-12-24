import re
import time
from datetime import timedelta
from unittest import mock

import pyotp
from django.contrib.auth.hashers import get_hasher
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from accounts import twofactor
from accounts.models import Device, LoginThrottle, User
from accounts.services import set_active
from audit.models import AuditEvent
from core.models import SiteSettings

from .helpers import CLI, PASSWORD, AppTestCase


class PasswordStorage(SimpleTestCase):
    def test_argon2id_is_the_default(self):
        self.assertTrue(get_hasher("default").encode("x", "saltsaltsalt").startswith("argon2$argon2id$"))


class SignIn(AppTestCase):
    def attempt(self, username="viewer", password="wrong", **kwargs):
        return self.client.post("/login/", {"username": username, "password": password}, **kwargs)

    def test_username_or_email_any_case(self):
        User.objects.filter(pk=self.viewer.pk).update(email="v@example.test")
        for name in ("viewer", "VIEWER", "V@example.test"):
            self.assertRedirects(self.attempt(name, PASSWORD), "/")
            self.client.post("/logout/")

    def test_same_answer_for_unknown_wrong_and_deactivated(self):
        set_active(CLI, self.manager, False)
        pages = [self.attempt(n, p) for n, p in (("nobody", "x"), ("viewer", "x"), ("manager", PASSWORD))]
        for page in pages:
            self.assertContains(page, "The username or password is wrong.")

    def test_sixth_try_is_blocked_even_with_the_right_password(self):
        for _ in range(5):
            self.assertEqual(self.attempt().status_code, 200)
        self.assertEqual(self.attempt(password=PASSWORD).status_code, 429)
        self.assertTrue(AuditEvent.objects.filter(action="login.blocked").exists())
        LoginThrottle.objects.update(locked_until=timezone.now() - timedelta(seconds=1))
        self.assertRedirects(self.attempt(password=PASSWORD), "/")

    def test_spraying_many_accounts_from_one_address_is_blocked(self):
        for n in range(25):
            self.attempt(f"user{n}")
        self.assertEqual(self.attempt("someone-new").status_code, 429)

    def test_a_success_does_not_reset_the_address_counter(self):
        for n in range(24):
            self.attempt(f"user{n}")
        self.attempt(password=PASSWORD)
        self.client.post("/logout/")
        self.attempt("x1")
        self.assertEqual(self.attempt("x2").status_code, 429)

    def test_forged_forwarding_header_does_not_change_the_address(self):
        for n in range(6):
            page = self.attempt(HTTP_X_FORWARDED_FOR=f"9.9.9.{n}, 10.0.0.7")
        self.assertEqual(page.status_code, 429)
        self.assertEqual(AuditEvent.objects.filter(action="login.failed").first().ip, "10.0.0.7")

    def test_unknown_usernames_are_not_logged(self):
        self.attempt("my-secret-password")
        self.assertFalse(AuditEvent.objects.filter(actor_name__contains="secret").exists())
        self.assertEqual(AuditEvent.objects.first().actor_name, "(unknown account)")

    def test_next_only_accepts_this_site(self):
        for target, expected in (("https://evil.test/", "/"), ("//evil.test", "/"), ("/items/", "/items/")):
            response = self.client.post("/login/", {"username": "viewer", "password": PASSWORD, "next": target})
            self.assertEqual(response.url, expected)
            self.client.post("/logout/")

    def test_session_key_changes_at_sign_in(self):
        self.client.get("/login/")
        session = self.client.session
        session["x"] = 1
        session.save()
        before = session.session_key
        self.sign_in(self.viewer)
        self.assertNotEqual(before, self.client.session.session_key)

    def test_deactivating_ends_the_session_at_once(self):
        self.sign_in(self.viewer)
        set_active(CLI, self.viewer, False)
        self.assertRedirects(self.client.get("/items/"), "/login/?next=/items/")

    def test_idle_and_absolute_limits(self):
        for key, age in (("seen", 31 * 60), ("started", 13 * 3600)):
            self.sign_in(self.viewer)
            session = self.client.session
            session[key] = int(time.time()) - age
            session.save()
            self.assertEqual(self.client.get("/items/").status_code, 302, key)

    def test_temporary_password_must_be_changed(self):
        User.objects.filter(pk=self.viewer.pk).update(must_change_password=True)
        self.sign_in(self.viewer)
        self.assertRedirects(self.client.get("/items/"), "/account/password/")
        new = "velvet-harbour-kettle-3"
        self.client.post("/account/password/", {"current": PASSWORD, "password": new, "repeat": new})
        self.assertEqual(self.client.get("/items/").status_code, 200)

    def test_weak_passwords_are_refused(self):
        self.sign_in(self.viewer)
        for weak in ("short", "password1234", "123456789012", "viewer-viewer"):
            page = self.client.post("/account/password/", {"current": PASSWORD, "password": weak, "repeat": weak})
            self.assertEqual(page.status_code, 200, weak)


class TwoStep(AppTestCase):
    def setUp(self):
        self.secret = pyotp.random_base32()
        self.codes = twofactor.enable(CLI, self.viewer, self.secret, pyotp.TOTP(self.secret).now())
        User.objects.update(totp_last_step=0)

    def first_step(self):
        return self.client.post("/login/", {"username": "viewer", "password": PASSWORD, "next": "/items/"})

    def test_password_alone_is_not_enough(self):
        self.assertRedirects(self.first_step(), "/login/code/")
        self.assertEqual(self.client.get("/items/").status_code, 302)

    def test_code_works_once(self):
        code = pyotp.TOTP(self.secret).now()
        self.first_step()
        self.assertRedirects(self.client.post("/login/code/", {"code": code}), "/items/")
        self.client.post("/logout/")
        self.first_step()
        self.assertEqual(self.client.post("/login/code/", {"code": code}).status_code, 200)

    def test_recovery_code_works_once(self):
        for expected in (302, 200):
            self.first_step()
            self.assertEqual(self.client.post("/login/code/", {"code": self.codes[0].lower()}).status_code, expected)
            self.client.post("/logout/")

    def test_code_guessing_is_limited_across_sign_ins(self):
        for _ in range(5):
            self.first_step()
            self.client.post("/login/code/", {"code": "000000"})
        self.first_step()
        self.assertEqual(self.client.post("/login/code/", {"code": "000000"}).status_code, 429)

    def test_secret_is_encrypted(self):
        self.viewer.refresh_from_db()
        self.assertNotIn(self.secret, self.viewer.totp_secret)
        self.assertEqual(twofactor.decrypt(self.viewer.totp_secret), self.secret)

    def test_can_be_required_for_administrators(self):
        SiteSettings.load()
        SiteSettings.objects.update(require_admin_2fa=True)
        self.sign_in(self.admin)
        self.assertRedirects(self.client.get("/"), "/account/two-step/")


class RememberedDevice(AppTestCase):
    def setUp(self):
        self.sign_in(self.admin, remember="on")

    def end_session(self):
        """What happens when the browser is closed or the session goes stale."""
        self.client.cookies.pop("sessionid", None)
        self.client.cookies.pop("__Host-session", None)

    @property
    def cookie(self):
        return next(c for name, c in self.client.cookies.items() if name.endswith("device"))

    def test_cookie_is_locked_down_and_stored_hashed(self):
        self.assertTrue(self.cookie["httponly"])
        self.assertEqual(self.cookie["samesite"], "Lax")
        self.assertNotIn(Device.objects.get().digest, self.cookie.value)

    def test_not_ticking_the_box_leaves_no_device(self):
        client = self.client_class()
        self.sign_in(self.viewer, client)
        self.assertFalse(any(n.endswith("device") for n in client.cookies))

    def test_scanning_later_needs_no_password(self):
        self.end_session()
        page = self.client.get(f"/b/{self.box.pk}")
        self.assertContains(page, "In here now")
        self.make_item("Cable")
        self.client.post(f"/b/{self.box.pk}/do/put", {"name": "Odd adapter", "amount": "2"})
        self.assertEqual(self.box.stock.get().quantity, 2)

    def test_stale_session_is_replaced_and_open_form_still_works(self):
        client = self.client_class(enforce_csrf_checks=True)
        client.cookies = self.client.cookies
        page = client.get(f"/b/{self.box.pk}/put?q=odd").content.decode()
        token = re.search(r'name="csrfmiddlewaretoken" value="(\w+)"', page)[1]
        session = client.session
        session["seen"] = 0
        session.save()
        response = client.post(f"/b/{self.box.pk}/do/put",
                               {"name": "Odd thing", "amount": "1", "csrfmiddlewaretoken": token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.box.stock.get().quantity, 1)

    def test_everything_sensitive_asks_for_the_password(self):
        item = self.make_item()
        self.end_session()
        for path in ("/manage/users/", "/manage/roles/", "/manage/settings/", "/manage/audit/", "/manage/backups/",
                     "/manage/categories/", "/manage/locations/", "/items/export/", "/items/import/",
                     f"/items/{item.pk}/edit/", f"/items/{item.pk}/delete/", "/account/two-step/"):
            self.assertIn("/login/confirm/", self.client.get(path).url, path)
        self.assertIn("/login/confirm/", self.client.post(f"/items/{item.pk}/archive/", {"archive": "1"}).url)
        item.refresh_from_db()
        self.assertFalse(item.is_archived)

    def test_typing_the_password_unlocks(self):
        self.end_session()
        self.client.get("/")
        wrong = self.client.post("/login/confirm/", {"password": "nope", "next": "/manage/users/"})
        self.assertEqual(wrong.status_code, 200)
        right = self.client.post("/login/confirm/", {"password": PASSWORD, "next": "/manage/users/"})
        self.assertRedirects(right, "/manage/users/")

    def test_confirming_is_rate_limited(self):
        self.end_session()
        self.client.get("/")
        for _ in range(5):
            self.client.post("/login/confirm/", {"password": "nope"})
        self.assertEqual(self.client.post("/login/confirm/", {"password": PASSWORD}).status_code, 429)

    def test_token_rotates_and_a_copied_cookie_ends_the_device(self):
        stolen = self.cookie.value
        name = next(n for n in self.client.cookies if n.endswith("device"))
        self.end_session()
        self.client.get("/")
        self.assertNotEqual(self.cookie.value, stolen)
        thief = self.client_class()
        thief.cookies[name] = stolen
        Device.objects.update(rotated_at=timezone.now() - timedelta(minutes=5))
        self.assertEqual(thief.get("/items/").status_code, 302)
        self.assertFalse(Device.objects.exists())
        self.assertTrue(AuditEvent.objects.filter(action="device.reused").exists())

    def test_two_pages_opened_together_both_work(self):
        second = self.client_class()
        second.cookies.load({k: v.value for k, v in self.client.cookies.items() if k.endswith("device")})
        self.end_session()
        self.assertEqual(self.client.get("/items/").status_code, 200)
        self.assertEqual(second.get("/items/").status_code, 200)

    def test_what_ends_it(self):
        def signed_in():
            self.end_session()
            return self.client.get("/items/").status_code == 200

        self.assertTrue(signed_in())
        with self.subTest("expiry"), mock.patch("accounts.devices.timezone.now",
                                                return_value=timezone.now() + timedelta(days=31)):
            self.assertFalse(signed_in())
        self.sign_in(self.admin, remember="on")
        with self.subTest("deactivation"):
            User.objects.filter(pk=self.admin.pk).update(is_active=False)
            self.assertFalse(signed_in())
            User.objects.filter(pk=self.admin.pk).update(is_active=True)
        self.sign_in(self.admin, remember="on")
        with self.subTest("switched off by the administrator"):
            SiteSettings.objects.update(remember_days=0)
            self.assertFalse(signed_in())
            SiteSettings.objects.update(remember_days=30)
        self.sign_in(self.admin, remember="on")
        with self.subTest("sign out"):
            self.client.post("/logout/")
            self.assertFalse(signed_in())

    def test_removing_a_lost_phone_ends_its_session(self):
        phone = self.client_class()
        self.sign_in(self.viewer, phone, remember="on")
        phone.cookies.pop("sessionid", None)
        self.assertEqual(phone.get("/items/").status_code, 200)
        self.client.post(f"/account/devices/{self.viewer.devices.get().pk}/remove/")
        self.assertEqual(phone.get("/items/").status_code, 302)

    def test_others_cannot_remove_my_device(self):
        client = self.sign_in(self.viewer, self.client_class())
        self.assertEqual(client.post(f"/account/devices/{Device.objects.get().pk}/remove/").status_code, 404)


@override_settings(SECURE_SSL_REDIRECT=True)
class Transport(AppTestCase):
    def test_plain_http_is_redirected_but_health_is_not(self):
        self.assertEqual(self.client.get("/login/").headers["Location"], "https://testserver/login/")
        self.assertEqual(self.client.get("/healthz").content, b"ok")
