from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from analysis_history.models import Analysis
@login_required
def index(request):
    qs=Analysis.objects.filter(user=request.user); total=qs.count(); urls=qs.filter(analysis_type="url"); audio=qs.filter(analysis_type="audio")
    risk=qs.values("risk_level").annotate(count=Count("id")); activity=qs.values("created_at__date").annotate(count=Count("id")).order_by("created_at__date")[:14]
    return render(request,"dashboard/index.html",{"total":total,"url_count":urls.count(),"audio_count":audio.count(),"phishing_count":urls.filter(prediction="Potentially Phishing").count(),"high_audio":audio.filter(risk_level="high").count(),"recent":qs[:6],"risk_labels":[x["risk_level"] for x in risk],"risk_values":[x["count"] for x in risk],"activity_labels":[x["created_at__date"].strftime("%b %d") for x in activity],"activity_values":[x["count"] for x in activity]})
def performance(request):
    import logging
    import joblib
    from django.conf import settings
    logger = logging.getLogger(__name__)
    root = settings.BASE_DIR / "ml" / "saved_models"
    metrics = {}
    errors = {}
    for kind in ("url", "audio"):
        path = root / f"{kind}_model.joblib"
        if not path.exists():
            metrics[kind] = None
            errors[kind] = f"Model file not found at {path}"
            continue
        try:
            artifact = joblib.load(path)
            metrics[kind] = artifact.get("metrics")
            if not metrics[kind]:
                errors[kind] = "Model loaded, but saved evaluation metrics are missing."
        except Exception as exc:
            logger.exception("Failed to load %s model from %s", kind, path)
            metrics[kind] = None
            errors[kind] = f"{type(exc).__name__}: {exc}"
    return render(request, "core/performance.html", {"metrics": metrics, "errors": errors})
