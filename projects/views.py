# файл отвечающий за 6 функций: список проектов
# страница проекта, создание проекта, редактирование
# завершение проекта и участие в проекте

import json

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project, Skill


'''список проектов'''


def project_list(request):
    projects = Project.objects.order_by("-created_at")
    active_skills = [s.strip() for s in request.GET.getlist("skill") if s.strip()]

    if active_skills:
        projects = projects.filter(skills__name__in=active_skills).distinct()

    all_skills = Skill.objects.order_by("name").values_list("name", flat=True).distinct()

    # Формируем готовые ссылки для каждого тега (добавить/убрать при клике)
    skill_chips = []
    for skill in all_skills:
        is_active = skill in active_skills
        params = request.GET.copy()
        current_list = [s for s in params.getlist("skill") if s.strip()]

        if is_active:
            current_list = [s for s in current_list if s != skill]
        else:
            current_list.append(skill)

        # Сбрасываем страницу при смене фильтра, чтобы не попасть на пустую
        params.pop("page", None)

        if current_list:
            params.setlist("skill", current_list)
        else:
            params.pop("skill", None)

        query_string = params.urlencode()
        url = f"?{query_string}" if query_string else request.path

        skill_chips.append({
            "name": skill,
            "is_active": is_active,
            "url": url,
        })

    paginator = Paginator(projects, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "projects/project_list.html",
        {
            "projects": page_obj,
            "page_obj": page_obj,
            "skill_chips": skill_chips,
            "active_skills": active_skills,
        },
    )


'''детальная страница проекта'''


def project_detail(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    context = {"project": project}
    return render(request, "projects/project-details.html", context)


'''создание проекта'''


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project_id=project.id)
    context = {"form": form, "is_edit": False}
    return render(request, "projects/create-project.html", context)


'''редактирование профиля'''


@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm(request.POST or None, instance=project)
        if form.is_valid():
            form.save()
            return redirect("projects:detail", project_id=project.id)
        return render(request, "projects/create-project.html", {"form": form, "is_edit": True})


'''завершение проекта'''


@require_POST
def complete_project(request, project_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse({"error": "Permission denied"}, status=403)
    if project.status != "open":
        return JsonResponse({"error": "Project is already closed"}, status=400)

    project.status = "closed"
    project.save()
    return JsonResponse({"status": "ok", "project_status": "closed"})


'''участие в проекте'''


@require_POST
def toggle_participate(request, project_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)
    project = get_object_or_404(Project, pk=project_id)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        participating = False
    else:
        project.participants.add(request.user)
        participating = True
    return JsonResponse({
        "status": "ok",
        "participating": participating,
        "participants_count": project.participants.count(),
    })


def skills_autocomplete(request):
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse([], safe=False)
    skills = (
        Skill.objects.filter(name__istartswith=q)
        .order_by("name")
        .values("id", "name")[:10]
    )
    return JsonResponse(list(skills), safe=False)


@require_POST
def add_project_skill(request, project_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse({"error": "Permission denied"}, status=403)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        data = request.POST

    skill_id = data.get("skill_id")
    name = (data.get("name") or "").strip()

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
        created = False
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse({"error": "skill_id or name required"}, status=400)

    added = not project.skills.filter(pk=skill.pk).exists()
    if added:
        project.skills.add(skill)

    return JsonResponse(
        {
            "id": skill.id,
            "name": skill.name,
            "skill_id": skill.id,
            "created": created,
            "added": added,
        }
    )


@require_POST
def remove_project_skill(request, project_id, skill_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse({"error": "Permission denied"}, status=403)

    skill = get_object_or_404(Skill, pk=skill_id)
    if not project.skills.filter(pk=skill.pk).exists():
        return JsonResponse({"error": "Skill not attached"}, status=404)

    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})
