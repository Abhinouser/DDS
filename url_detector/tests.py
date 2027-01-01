from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from ml.url_detector.feature_extraction import extract_features, FEATURE_NAMES
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
class URLDetectorTests(TestCase):
    def setUp(self): self.user=User.objects.create_user("u",password="pass");self.client.login(username="u",password="pass")
    def test_url_validation(self):
        r=self.client.post(reverse("url_detector:detect"),{"url":"javascript:alert(1)"});self.assertEqual(r.status_code,200);self.assertTrue(r.context["form"].errors)
    def test_model_unavailable_no_prediction(self):
        r=self.client.post(reverse("url_detector:detect"),{"url":"https://example.com"});self.assertIn("unavailable",r.context["result"])
    def test_feature_shape_and_ip(self):
        values=extract_features("http://192.168.1.1/a");self.assertEqual(len(values),len(FEATURE_NAMES));self.assertEqual(values[5],1)
    def test_model_prediction_pipeline(self):
        class Model:
            def predict(self, rows): self.assert_shape=rows[0]; return [1]
        with TemporaryDirectory() as directory:
            model_path=Path(directory)/"url.joblib";model_path.touch()
            with patch("ml.url_detector.predict.MODEL_PATH",model_path),patch("ml.url_detector.predict.joblib.load",return_value={"feature_names":FEATURE_NAMES,"model":Model()}):
                from ml.url_detector.predict import predict
                self.assertEqual(predict("https://example.com")["prediction"],"Potentially Phishing")
