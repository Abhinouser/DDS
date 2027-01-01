from django.test import TestCase
from django.urls import reverse
class CoreTests(TestCase):
    def test_landing_and_about(self):
        self.assertEqual(self.client.get(reverse("core:landing")).status_code,200)
        self.assertEqual(self.client.get(reverse("core:about")).status_code,200)
