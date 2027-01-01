from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from analysis_history.models import Analysis
class DashboardTests(TestCase):
    def test_counts_from_current_user(self):
        a=User.objects.create_user("a",password="pass");b=User.objects.create_user("b",password="pass")
        Analysis.objects.create(user=a,analysis_type="url",input_summary="x",prediction="Potentially Phishing",risk_level="high")
        Analysis.objects.create(user=b,analysis_type="audio",input_summary="y",prediction="Synthetic",risk_level="high")
        self.client.login(username="a",password="pass");r=self.client.get(reverse("dashboard:index"));self.assertEqual(r.context["total"],1);self.assertEqual(r.context["phishing_count"],1)
