from django.urls import path

from .api_views import JournalEntryAPIView, JournalEntryDeleteAPIView, JournalMonthAPIView

app_name = "journal_api"

urlpatterns = [
    path("month/", JournalMonthAPIView.as_view(), name="month"),
    path("entry/<str:date_str>/", JournalEntryAPIView.as_view(), name="entry"),
    path("entry/<str:date_str>/delete/", JournalEntryDeleteAPIView.as_view(), name="entry_delete"),
]
