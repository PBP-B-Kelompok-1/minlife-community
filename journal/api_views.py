from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated, ParseError, UnsupportedMediaType
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from users.authentication import CsrfExemptSessionAuthentication

from .entry_data import entry_data, entry_detail_data, parse_date, read_month
from .models import JournalEntry
from .serializers import (
    JournalEntryDetailSerializer,
    JournalEntryWriteSerializer,
    JournalErrorSerializer,
    JournalMonthSerializer,
)


class JournalAPIView(APIView):
    # Preserve the session-cookie contract used by released Android clients.
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer]

    def handle_exception(self, exc):
        if isinstance(exc, NotAuthenticated):
            return Response(
                {"error": "Sesi habis, silakan login lagi."},
                status=status.HTTP_401_UNAUTHORIZED,
                exception=True,
            )
        if isinstance(exc, (ParseError, UnsupportedMediaType)):
            return Response(
                {"error": "Data tidak valid."},
                status=status.HTTP_400_BAD_REQUEST,
                exception=True,
            )
        return super().handle_exception(exc)


class JournalMonthAPIView(JournalAPIView):
    @extend_schema(
        tags=["Journal"],
        parameters=[
            OpenApiParameter("year", int),
            OpenApiParameter("month", int),
        ],
        responses={200: JournalMonthSerializer, 401: JournalErrorSerializer},
    )
    def get(self, request):
        year, month = read_month(request.query_params, timezone.localdate())
        entries = [
            entry_data(entry)
            for entry in JournalEntry.objects.filter(
                user=request.user, date__year=year, date__month=month,
            )
        ]
        payload = {"year": year, "month": month, "count": len(entries), "entries": entries}
        return Response(JournalMonthSerializer(payload).data)


class JournalEntryAPIView(JournalAPIView):
    @extend_schema(tags=["Journal"], responses={200: JournalEntryDetailSerializer, 401: JournalErrorSerializer})
    def get(self, request, date_str):
        day = parse_date(date_str)
        entry = JournalEntry.objects.filter(user=request.user, date=day).first()
        return Response(JournalEntryDetailSerializer(entry_detail_data(day, entry)).data)

    @extend_schema(
        tags=["Journal"],
        request=JournalEntryWriteSerializer,
        responses={
            200: JournalEntryDetailSerializer,
            201: JournalEntryDetailSerializer,
            400: JournalErrorSerializer,
            401: JournalErrorSerializer,
        },
    )
    def post(self, request, date_str):
        day = parse_date(date_str)
        serializer = JournalEntryWriteSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors.get("content")
            return Response(
                {"error": str(errors[0]) if errors else "Data tidak valid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        entry, created = JournalEntry.objects.update_or_create(
            user=request.user, date=day, defaults=serializer.validated_data,
        )
        return Response(
            JournalEntryDetailSerializer(entry_detail_data(day, entry)).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Journal"],
        responses={200: JournalEntryDetailSerializer, 401: JournalErrorSerializer, 404: JournalErrorSerializer},
    )
    def delete(self, request, date_str):
        day = parse_date(date_str)
        deleted, _ = JournalEntry.objects.filter(user=request.user, date=day).delete()
        if not deleted:
            return Response({"error": "Entry tidak ditemukan."}, status=status.HTTP_404_NOT_FOUND)
        return Response(JournalEntryDetailSerializer(entry_detail_data(day, None)).data)


class JournalEntryDeleteAPIView(JournalEntryAPIView):
    # The released Flutter client uses POST for this delete alias.
    http_method_names = ["post", "options"]

    @extend_schema(
        tags=["Journal"],
        request=None,
        responses={200: JournalEntryDetailSerializer, 401: JournalErrorSerializer, 404: JournalErrorSerializer},
    )
    def post(self, request, date_str):
        return self.delete(request, date_str)
