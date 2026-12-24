import json
from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from projects.forms import ProjectForm
from projects.models import Project, Skill
from team_finder.constants import (
    SKILLS_AUTOCOMPLETE_LIMIT,
    STATUS_CLOSED,
    STATUS_OPEN,
)
from team_finder.service import paginate_queryset


def project_list(request):
    """Отображает список проектов с фильтрацией по навыкам и пагинацией."""
    projects = (
        Project.objects.select_related("owner")
        .prefetch_related("participants", "skills")
        .order_by("-created_at")
    )
    active_skills = [s.strip() for s in request.GET.getlist("skill") if s.strip()]

    if active_skills:
        projects = projects.filter(skills__name__in=active_skills).distinct()

    all_skills = (
        Skill.objects.order_by("name").values_list("name", flat=True).distinct()
    )

    skill_chips = []
    for skill in all_skills:
        is_active = skill in active_skills
        params = request.GET.copy()
        current_list = [s for s in params.getlist("skill") if s.strip()]

        if is_active:
            current_list = [s for s in current_list if s != skill]
        else:
            current_list.append(skill)

        params.pop("page", None)

        if current_list:
            params.setlist("skill", current_list)
        else:
            params.pop("skill", None)

        query_string = params.urlencode()
        url = f"?{query_string}" if query_string else request.path

        skill_chips.append(
            {
                "name": skill,
                "is_active": is_active,
                "url": url,
            }
        )

    page_obj = paginate_queryset(request, projects)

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


def project_detail(request, project_id):
    """Отображает детальную страницу проекта."""
    project = get_object_or_404(Project, pk=project_id)
    context = {"project": project}
    return render(request, "projects/project-details.html", context)


@login_required
def create_project(request):
    """Создаёт новый проект и добавляет автора в участники."""
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project_id=project.id)
    context = {"form": form, "is_edit": False}
    return render(request, "projects/create-project.html", context)


@login_required
def edit_project(request, project_id):
    """Редактирует существующий проект (доступно только владельцу)."""
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return redirect("projects:detail", project_id=project.id)

    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect("projects:detail", project_id=project.id)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": True},
    )


@require_POST
def complete_project(request, project_id):
    """Завершает открытый проект (доступно только владельцу)."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=HTTPStatus.FORBIDDEN,
        )
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"error": "Permission denied"},
            status=HTTPStatus.FORBIDDEN,
        )
    if project.status != STATUS_OPEN:
        return JsonResponse(
            {"error": "Project is already closed"},
            status=HTTPStatus.BAD_REQUEST,
        )

    project.status = STATUS_CLOSED
    project.save()
    return JsonResponse({"status": "ok", "project_status": project.status})


@require_POST
def toggle_participate(request, project_id):
    """Добавляет или удаляет текущего пользователя из участников проекта."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=HTTPStatus.FORBIDDEN,
        )
    project = get_object_or_404(Project, pk=project_id)
    if is_participating := project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)
    return JsonResponse(
        {
            "status": "ok",
            "participating": not is_participating,
            "participants_count": project.participants.count(),
        }
    )


def skills_autocomplete(request):
    """Возвращает подсказки навыков по началу строки."""
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse([], safe=False)
    skills = (
        Skill.objects.filter(name__istartswith=q)
        .order_by("name")
        .values("id", "name")[:SKILLS_AUTOCOMPLETE_LIMIT]
    )
    return JsonResponse(list(skills), safe=False)


@require_POST
def add_project_skill(request, project_id):
    """Привязывает навык к проекту (при необходимости создаёт новый)."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=HTTPStatus.FORBIDDEN,
        )
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"error": "Permission denied"},
            status=HTTPStatus.FORBIDDEN,
        )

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
        return JsonResponse(
            {"error": "skill_id or name required"},
            status=HTTPStatus.BAD_REQUEST,
        )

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
    """Отвязывает навык от проекта."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required"},
            status=HTTPStatus.FORBIDDEN,
        )
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"error": "Permission denied"},
            status=HTTPStatus.FORBIDDEN,
        )

    skill = get_object_or_404(Skill, pk=skill_id)
    if not project.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {"error": "Skill not attached"},
            status=HTTPStatus.NOT_FOUND,
        )

    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})
