import os, tempfile
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from analysis_history.models import Analysis
from .forms import AudioUploadForm
from ml.audio_detector.predict import predict, ModelUnavailable
@login_required
def detector(request):
    result=None; form=AudioUploadForm(request.POST or None,request.FILES or None)
    if request.method=="POST" and form.is_valid():
        uploaded=form.cleaned_data["audio"]; suffix=".wav" if uploaded.name.lower().endswith(".wav") else ".mp3"; temp_path=None
        try:
            with tempfile.NamedTemporaryFile(suffix=suffix,delete=False) as tmp:
                for chunk in uploaded.chunks(): tmp.write(chunk)
                temp_path=tmp.name
            result=predict(temp_path)
            if result.get("audio_type") == "Song / Music":
                result["recommendations"]=["This recording shows rhythmic or wideband music characteristics rather than plain speech.","Background music and beats reduce voice-only synthetic detection reliability.","For voice verification, upload an isolated speech clip without background music."]
            else:
                result["recommendations"]=["Treat this as a risk signal, not proof of synthetic speech.","Verify the speaker through a separate trusted channel.","Noise, compression, unseen voice generators, and dataset limits can affect results."]
            details = {**result["feature_summary"], "audio_type": result.get("audio_type", "Speech")}
            item=Analysis.objects.create(user=request.user,analysis_type="audio",input_summary=f"{uploaded.name[:180]} · {result['duration']:.1f}s",prediction=result["prediction"],risk_level=result["risk_level"],confidence=result["ai_voice_score"],details=details);result["item"]=item
        except (ModelUnavailable,RuntimeError,ValueError) as exc: result={"unavailable":str(exc)}
        finally:
            if temp_path and os.path.exists(temp_path): os.remove(temp_path)
    return render(request,"audio_detector/detector.html",{"form":form,"result":result})
