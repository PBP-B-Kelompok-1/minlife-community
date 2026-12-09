from rest_framework import serializers

from .entry_data import MAX_LENGTH, validate_entry_payload
from .models import JournalEntry


class JournalEntrySummarySerializer(serializers.Serializer):
    date = serializers.DateField()
    snippet = serializers.CharField()
    visibility = serializers.ChoiceField(choices=JournalEntry.Visibility.choices)
    updated = serializers.CharField()


class JournalEntryDetailSerializer(JournalEntrySummarySerializer):
    snippet = serializers.CharField(required=False)
    updated = serializers.CharField(required=False)
    exists = serializers.BooleanField()
    content = serializers.CharField(allow_blank=True)


class JournalMonthSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    count = serializers.IntegerField()
    entries = JournalEntrySummarySerializer(many=True)


class JournalEntryWriteSerializer(serializers.Serializer):
    content = serializers.CharField(max_length=MAX_LENGTH)
    visibility = serializers.ChoiceField(
        choices=JournalEntry.Visibility.choices,
        default=JournalEntry.Visibility.PRIVATE,
    )

    def to_internal_value(self, data):
        try:
            return validate_entry_payload(data)
        except ValueError as error:
            raise serializers.ValidationError({"content": [str(error)]}) from error


class JournalErrorSerializer(serializers.Serializer):
    error = serializers.CharField()
