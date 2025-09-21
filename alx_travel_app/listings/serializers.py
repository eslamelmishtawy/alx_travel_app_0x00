from __future__ import annotations

from decimal import Decimal

from django.db.models import Avg
from rest_framework import serializers

from .models import Booking, Listing


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for `Booking` objects."""

    class Meta:
        model = Booking
        fields = [
            "id",
            "listing",
            "guest_name",
            "guest_email",
            "check_in",
            "check_out",
            "number_of_guests",
            "total_price",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "created_at", "updated_at")


class ListingSerializer(serializers.ModelSerializer):
    """Serializer for `Listing` objects."""

    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Listing
        fields = [
            "id",
            "title",
            "description",
            "location",
            "price_per_night",
            "capacity",
            "amenities",
            "image_url",
            "is_active",
            "average_rating",
            "review_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "average_rating", "review_count", "created_at", "updated_at")

    def get_average_rating(self, obj: Listing) -> Decimal | None:
        average = obj.reviews.aggregate(avg=Avg("rating")).get("avg")
        if average is None:
            return None
        return round(Decimal(str(average)), 2)

    def get_review_count(self, obj: Listing) -> int:
        return obj.reviews.count()
