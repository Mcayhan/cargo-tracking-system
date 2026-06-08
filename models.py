"""Data models for the Cargo Tracking System."""


class User:
    """Represents a system user."""

    def __init__(self, user_id, username, password, role, branch_id=None):
        self.user_id = user_id
        self.username = username
        self.password = password
        self.role = role
        self.branch_id = branch_id


class Seller(User):
    """Seller user with cargo creation privileges."""

    def __init__(self, user_id, username, password, branch_id=None):
        User.__init__(self, user_id, username, password, "seller", branch_id)


class Courier(User):
    """Courier user responsible for status updates."""

    def __init__(self, user_id, username, password, branch_id=None):
        User.__init__(self, user_id, username, password, "courier", branch_id)


class Branch:
    """Represents a carrier company."""

    def __init__(self, branch_id, name, address):
        self.branch_id = branch_id
        self.name = name
        self.address = address


class Cargo:
    """Represents a shipment."""

    def __init__(
        self,
        cargo_id,
        tracking_id,
        sender_name,
        receiver_name,
        carrier_id,
        status,
        carrier_name=None,
        receiver_address="",
    ):
        self.cargo_id = cargo_id
        self.tracking_id = tracking_id
        self.sender_name = sender_name
        self.receiver_name = receiver_name
        self.carrier_id = carrier_id
        self.status = status
        self.carrier_name = carrier_name
        self.receiver_address = receiver_address


class TrackingRecord:
    """Represents a single tracking event."""

    def __init__(self, record_id, cargo_id, timestamp, location, status, notes=None):
        self.record_id = record_id
        self.cargo_id = cargo_id
        self.timestamp = timestamp
        self.location = location
        self.status = status
        self.notes = notes


