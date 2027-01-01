from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from ml.audio_detector.feature_extraction import FEATURE_NAMES
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
class AudioDetectorTests(TestCase):
    def setUp(self):self.user=User.objects.create_user("u",password="pass");self.client.login(username="u",password="pass")
    def test_reject_invalid_extension(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        f=SimpleUploadedFile("bad.exe",b"not audio",content_type="application/octet-stream");r=self.client.post(reverse("audio_detector:detect"),{"audio":f});self.assertTrue(r.context["form"].errors)
    def test_features_contract(self):self.assertEqual(len(FEATURE_NAMES),19)
    def test_model_prediction_pipeline(self):
        class Model:
            classes_=[0,1]
            def predict_proba(self, rows): return [[.1,.9]]
        with TemporaryDirectory() as directory:
            model_path=Path(directory)/"audio.joblib";model_path.touch()
            with patch("ml.audio_detector.predict.MODEL_PATH",model_path),patch("ml.audio_detector.predict.joblib.load",return_value={"feature_names":FEATURE_NAMES,"decision_threshold":.8,"model":Model()}),patch("ml.audio_detector.predict.extract_features",return_value=([0.0]*19,2.5)):
                from ml.audio_detector.predict import predict
                result=predict("recording.wav")
                self.assertEqual(result["prediction"],"Synthetic-like Speech Indicators")
                self.assertEqual(result["risk_level"],"high")
                self.assertEqual(result["audio_type"],"AI Voice")
                self.assertEqual(result["ai_voice_score"],90.0)
    def test_calibrated_low_and_high_risk_scores(self):
        class Model:
            classes_=[0,1]
            def __init__(self,p):self.p=p
            def predict_proba(self, rows): return [[1-self.p,self.p]]
        class Cal:
            def __init__(self,c):self.c=c
            def predict_proba(self, rows): return [[1-self.c,self.c]]
        with TemporaryDirectory() as directory:
            model_path=Path(directory)/"audio.joblib";model_path.touch()
            from ml.audio_detector.predict import predict
            with patch("ml.audio_detector.predict.MODEL_PATH",model_path),patch("ml.audio_detector.predict.joblib.load",return_value={"feature_names":FEATURE_NAMES,"decision_threshold":.77,"model":Model(.75),"calibrator":Cal(.32)}),patch("ml.audio_detector.predict.extract_features",return_value=([0.0]*19,2.2)):
                low_res=predict("human.wav")
                self.assertEqual(low_res["risk_level"],"low")
                self.assertEqual(low_res["audio_type"],"Human Voice")
                self.assertEqual(low_res["ai_voice_score"],32.0)
            with patch("ml.audio_detector.predict.MODEL_PATH",model_path),patch("ml.audio_detector.predict.joblib.load",return_value={"feature_names":FEATURE_NAMES,"decision_threshold":.77,"model":Model(.82),"calibrator":Cal(.68)}),patch("ml.audio_detector.predict.extract_features",return_value=([0.0]*19,15.0)):
                high_res=predict("ai.wav")
                self.assertEqual(high_res["risk_level"],"high")
                self.assertEqual(high_res["audio_type"],"AI Voice")
                self.assertEqual(high_res["ai_voice_score"],68.0)
    def test_music_detection(self):
        class Model:
            classes_=[0,1]
            def predict_proba(self, rows): return [[.12,.88]]
        music_metrics={"rms_mean":0.06,"silence_ratio":0.02,"beat_periodicity":0.78,"centroid":4200.0,"rolloff":7800.0,"zcr":0.32,"flatness":0.18}
        with TemporaryDirectory() as directory:
            model_path=Path(directory)/"audio.joblib";model_path.touch()
            from ml.audio_detector.predict import predict
            with patch("ml.audio_detector.predict.MODEL_PATH",model_path),patch("ml.audio_detector.predict.joblib.load",return_value={"feature_names":FEATURE_NAMES,"decision_threshold":.77,"model":Model()}),patch("ml.audio_detector.predict.extract_features",return_value=([0.0]*19,7.8)),patch("ml.audio_detector.predict._compute_music_metrics",return_value=music_metrics):
                song_res=predict("song.wav")
                self.assertEqual(song_res["audio_type"],"Song / Music")
                self.assertEqual(song_res["prediction"],"Song / Music Detected")
                self.assertEqual(song_res["risk_level"],"low")
                self.assertEqual(song_res["ai_voice_score"],88.0)
