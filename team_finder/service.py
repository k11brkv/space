from django.core.paginator import Paginator

from team_finder.constants import ITEMS_PER_PAGE


def paginate_queryset(request, queryset, per_page=ITEMS_PER_PAGE):
    """Возвращает объект страницы пагинатора для переданного queryset."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)
