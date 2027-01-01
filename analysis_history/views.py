from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Analysis
@login_required
def history(request):
    qs = Analysis.objects.filter(user=request.user)
    kind = request.GET.get("type", "")
    query = request.GET.get("q", "").strip()
    if kind in {"url", "audio"}: qs = qs.filter(analysis_type=kind)
    if query: qs = qs.filter(input_summary__icontains=query)
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "history/list.html", {"page": page, "kind": kind, "query": query})
@login_required
def detail(request, pk):
    item = get_object_or_404(Analysis, pk=pk, user=request.user)
    return render(request, "history/detail.html", {"item": item})
@login_required
@require_POST
def delete(request, pk):
    get_object_or_404(Analysis, pk=pk, user=request.user).delete()
    return redirect("history:list")
@login_required
@require_POST
def clear(request):
    Analysis.objects.filter(user=request.user).delete()
    return redirect("history:list")
