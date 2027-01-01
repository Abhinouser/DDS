from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from analysis_history.models import Analysis
from .forms import URLForm
from ml.url_detector.predict import predict, ModelUnavailable
@login_required
def detector(request):
    result = None; form = URLForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        url = form.cleaned_data["url"]
        try:
            result = predict(url)
            result["recommendations"] = ["Check the domain spelling and sender context.", "Do not enter credentials from a link you did not expect.", "HTTPS protects the connection but does not prove a site is trustworthy."]
            item = Analysis.objects.create(user=request.user, analysis_type="url", input_summary=url[:500], prediction=result["prediction"], risk_level=result["risk_level"], confidence=result["confidence"], details=result["indicators"])
            result["item"] = item
        except ModelUnavailable as exc: result = {"unavailable": str(exc)}
    return render(request, "url_detector/detector.html", {"form": form, "result": result})
