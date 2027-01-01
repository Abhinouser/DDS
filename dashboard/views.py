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
    from pathlib import Path
    import joblib
    root=Path(__file__).resolve().parents[1]/"ml"/"saved_models"; metrics={}
    for kind in ("url","audio"):
        path=root/f"{kind}_model.joblib"
        try: metrics[kind]=joblib.load(path).get("metrics") if path.exists() else None
        except Exception: metrics[kind]=None
    return render(request,"core/performance.html",{"metrics":metrics})
