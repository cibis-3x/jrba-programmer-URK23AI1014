import math


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is requested."""


# AI-assisted (Gemini), checked by me
class Parcel:
    """Base class for a Vaigai Parcel Service parcel."""

    service = "base"
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if (
            not isinstance(parcel_id, str)
            or len(parcel_id) != 7
            or parcel_id[:3] != "VPS"
            or not parcel_id[3:].isdigit()
        ):
            raise ValueError(f"Invalid parcel id: {parcel_id}")

        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender must be a non-empty string")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination must be a non-empty string")

        if (
            not isinstance(weight_kg, (int, float))
            or isinstance(weight_kg, bool)
            or weight_kg <= 0
            or weight_kg > 30
        ):
            raise ValueError(f"Invalid weight_kg: {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return weight rounded up to the next whole kg (minimum 1 kg)."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return the shipping charge in rupees."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Advance parcel to the next delivery status."""
        if self.status not in self._NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = self._NEXT_STATUS[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark an in-transit or out-for-delivery parcel as RETURNED."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return parcel from status {self.status}")
        self.status = "RETURNED"
        self.history.append("RETURNED")

    def to_dict(self):
        """Return a dictionary representation of the parcel."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return (
            f"{self.__class__.__name__}({self.parcel_id!r}, "
            f"{self.destination!r}, {self.weight_kg} kg, {self.status})"
        )


class StandardParcel(Parcel):
    """Standard delivery parcel."""

    service = "standard"

    def charge(self):
        """Return Rs 40 base plus Rs 20 per billable kg."""
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express delivery parcel."""

    service = "express"

    def charge(self):
        """Return Rs 60 base plus Rs 30 per billable kg."""
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile delivery parcel priced as StandardParcel plus Rs 25 handling."""

    service = "fragile"

    def charge(self):
        """Return standard charge plus Rs 25 handling fee."""
        return super().charge() + 25


_SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


# AI-assisted (Gemini), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the appropriate Parcel subclass for the given service name."""
    if not isinstance(service, str):
        raise ValueError(f"Unknown service: {service}")
    cleaned = service.strip()
    cls = _SERVICE_CLASSES.get(cleaned.lower())
    if cls is None:
        raise ValueError(f"Unknown service: {cleaned}")
    return cls(parcel_id, sender, destination, weight_kg)


# AI-assisted (Gemini), checked by me
class Hub:
    """Manages parcels booked at a Vaigai Parcel Service hub."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel to the hub, rejecting duplicate parcel IDs."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with parcel_id, or None if not found."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return a list of parcels for destination in insertion order."""
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        """Return a dict mapping each present status to its parcel count."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return total charges of all parcels except those marked RETURNED."""
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
