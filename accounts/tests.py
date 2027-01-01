from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
class AccountTests(TestCase):
    def test_register_login_logout(self):
        response = self.client.post(reverse("accounts:register"), {"username":"tester", "email":"t@example.com", "password1":"StrongPass!2026", "password2":"StrongPass!2026"})
        self.assertEqual(response.status_code, 302); self.assertTrue(User.objects.filter(username="tester").exists())
        response = self.client.post(reverse("accounts:logout")); self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(reverse("accounts:login"), {"username":"tester", "password":"StrongPass!2026"}); self.assertEqual(response.status_code, 302)
    def test_duplicate_email_rejected(self):
        User.objects.create_user("one", email="x@example.com", password="pass")
        response = self.client.post(reverse("accounts:register"), {"username":"two", "email":"X@example.com", "password1":"StrongPass!2026", "password2":"StrongPass!2026"})
        self.assertEqual(response.status_code, 200)
