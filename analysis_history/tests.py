from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Analysis
class HistoryTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("a", password="pass")
        self.b = User.objects.create_user("b", password="pass")
        self.item = Analysis.objects.create(user=self.a, analysis_type="url", input_summary="example.com", prediction="Potentially Phishing", risk_level="high")
    def test_private_history_and_detail(self):
        self.client.login(username="b", password="pass")
        self.assertEqual(self.client.get(reverse("history:list")).context["page"].paginator.count, 0)
        self.assertEqual(self.client.get(reverse("history:detail", args=[self.item.pk])).status_code, 404)
    def test_delete_requires_post(self):
        self.client.login(username="a", password="pass")
        self.assertEqual(self.client.get(reverse("history:delete", args=[self.item.pk])).status_code, 405)
