def find_record(store, key, value):
    return store.find_by(key, value)


def sync_equipment_status(equipment):
    if equipment.get("status") == "Unavailable":
        return equipment
    quantity = int(equipment.get("quantity", 0) or 0)
    available = int(equipment.get("available_quantity", 0) or 0)
    equipment["status"] = "Borrowed" if available <= 0 and quantity > 0 else "Available"
    return equipment


def is_borrowable(equipment):
    return bool(equipment) and equipment.get("status") != "Unavailable" and int(
        equipment.get("available_quantity", 0) or 0
    ) > 0
