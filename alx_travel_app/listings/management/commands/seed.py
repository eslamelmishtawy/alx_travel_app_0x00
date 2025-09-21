from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from ...models import Booking, Listing, Review

SAMPLE_LISTINGS = [
    {
        "title": "Beachside Bungalow",
        "description": "Relax in a sunny beach bungalow with private access to the shoreline and complimentary breakfast.",
        "location": "Miami, United States",
        "price_per_night": Decimal("180.00"),
        "capacity": 4,
        "amenities": ["Ocean view", "Wi-Fi", "Air conditioning", "Kitchen"],
        "image_url": "https://example.com/images/beachside-bungalow.jpg",
        "bookings": [
            {
                "guest_name": "Taylor Jenkins",
                "guest_email": "taylor.jenkins@example.com",
                "check_in": date(2024, 7, 10),
                "check_out": date(2024, 7, 15),
                "number_of_guests": 2,
                "total_price": Decimal("900.00"),
                "status": Booking.CONFIRMED,
            },
            {
                "guest_name": "Jordan Miles",
                "guest_email": "jordan.miles@example.com",
                "check_in": date(2024, 8, 2),
                "check_out": date(2024, 8, 6),
                "number_of_guests": 4,
                "total_price": Decimal("720.00"),
                "status": Booking.PENDING,
            },
        ],
        "reviews": [
            {
                "reviewer_name": "Alex Morgan",
                "rating": 5,
                "comment": "Beautiful stay! The beach view was breathtaking and the host was very accommodating.",
            },
            {
                "reviewer_name": "Jamie Lee",
                "rating": 4,
                "comment": "Great location and amenities. The Wi-Fi could have been faster, though.",
            },
        ],
    },
    {
        "title": "Mountain Retreat Cabin",
        "description": "Cozy up in a private cabin nestled in the mountains with a hot tub and fireplace.",
        "location": "Aspen, United States",
        "price_per_night": Decimal("220.00"),
        "capacity": 6,
        "amenities": ["Hot tub", "Fireplace", "Hiking trails", "Washer"],
        "image_url": "https://example.com/images/mountain-retreat.jpg",
        "bookings": [
            {
                "guest_name": "Morgan Lee",
                "guest_email": "morgan.lee@example.com",
                "check_in": date(2024, 12, 18),
                "check_out": date(2024, 12, 23),
                "number_of_guests": 5,
                "total_price": Decimal("1100.00"),
                "status": Booking.CONFIRMED,
            }
        ],
        "reviews": [
            {
                "reviewer_name": "Chris Johnson",
                "rating": 5,
                "comment": "Perfect winter getaway! The hot tub after skiing was a highlight.",
            },
            {
                "reviewer_name": "Taylor Kim",
                "rating": 4,
                "comment": "Cabin was charming and very clean. Driveway was a bit icy, so drive carefully!",
            },
        ],
    },
    {
        "title": "City Center Loft",
        "description": "Modern loft in the heart of the city, steps away from museums, restaurants, and nightlife.",
        "location": "Paris, France",
        "price_per_night": Decimal("150.00"),
        "capacity": 2,
        "amenities": ["Elevator", "Balcony", "Washer", "Coffee maker"],
        "image_url": "https://example.com/images/city-center-loft.jpg",
        "bookings": [
            {
                "guest_name": "Samira Patel",
                "guest_email": "samira.patel@example.com",
                "check_in": date(2024, 9, 1),
                "check_out": date(2024, 9, 5),
                "number_of_guests": 2,
                "total_price": Decimal("600.00"),
                "status": Booking.CONFIRMED,
            },
            {
                "guest_name": "Elliot Harper",
                "guest_email": "elliot.harper@example.com",
                "check_in": date(2024, 10, 12),
                "check_out": date(2024, 10, 16),
                "number_of_guests": 1,
                "total_price": Decimal("600.00"),
                "status": Booking.CANCELLED,
            },
        ],
        "reviews": [
            {
                "reviewer_name": "Riley Chen",
                "rating": 4,
                "comment": "Stylish spot with an amazing location. Perfect for a weekend in Paris!",
            },
            {
                "reviewer_name": "Jordan Hayes",
                "rating": 5,
                "comment": "Loved the decor and the host's recommendations for local cafes.",
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Populate the database with sample listings, bookings, and reviews."

    def handle(self, *args, **options) -> None:
        with transaction.atomic():
            listing_stats = {"created": 0, "updated": 0}
            booking_stats = {"created": 0, "updated": 0}
            review_stats = {"created": 0, "updated": 0}

            for listing_entry in SAMPLE_LISTINGS:
                listing_payload = {
                    key: value for key, value in listing_entry.items() if key not in {"bookings", "reviews"}
                }
                lookup = {"title": listing_payload["title"]}
                defaults = {key: value for key, value in listing_payload.items() if key != "title"}
                listing, created = Listing.objects.update_or_create(defaults=defaults, **lookup)
                listing_stats["created" if created else "updated"] += 1

                for booking_data in listing_entry.get("bookings", []):
                    booking_lookup = {
                        "listing": listing,
                        "guest_email": booking_data["guest_email"],
                        "check_in": booking_data["check_in"],
                        "check_out": booking_data["check_out"],
                    }
                    booking_defaults = {
                        "guest_name": booking_data["guest_name"],
                        "number_of_guests": booking_data["number_of_guests"],
                        "total_price": booking_data["total_price"],
                        "status": booking_data.get("status", Booking.PENDING),
                    }
                    booking, created_booking = Booking.objects.update_or_create(
                        defaults=booking_defaults,
                        **booking_lookup,
                    )
                    booking_stats["created" if created_booking else "updated"] += 1

                for review_data in listing_entry.get("reviews", []):
                    review_lookup = {
                        "listing": listing,
                        "reviewer_name": review_data["reviewer_name"],
                    }
                    review_defaults = {
                        "rating": review_data["rating"],
                        "comment": review_data.get("comment", ""),
                    }
                    _, created_review = Review.objects.update_or_create(
                        defaults=review_defaults,
                        **review_lookup,
                    )
                    review_stats["created" if created_review else "updated"] += 1

        self.stdout.write("Seed operation completed:")
        self.stdout.write(
            f" - Listings: {listing_stats['created']} created, {listing_stats['updated']} updated"
        )
        self.stdout.write(
            f" - Bookings: {booking_stats['created']} created, {booking_stats['updated']} updated"
        )
        self.stdout.write(
            f" - Reviews: {review_stats['created']} created, {review_stats['updated']} updated"
        )
        self.stdout.write(self.style.SUCCESS("Database successfully seeded with sample data."))
