from django.db import transaction
from django.db.models import Model
from rest_framework.exceptions import ValidationError

from restaurant.models import Dish, Table, Order


@transaction.atomic()
def update_dish(dish_id: int, validated_data: dict) -> Dish:
    dish = Dish.objects.select_for_update().get(pk=dish_id)
    changed_fields = {
        field
        for field, value in validated_data.items()
        if field != 'available' and getattr(dish, field) != value
    }
    if changed_fields and dish.order_items.exists():
        raise ValidationError(
            {'detail': 'Cannot modify dish details while it is in an active order (only availability can change).'}
        )
    for attr, value in validated_data.items():
        setattr(dish, attr, value)
    dish.save()
    return dish


@transaction.atomic()
def delete_dish(dish_id) -> None:
    dish = Dish.objects.select_for_update().get(pk=dish_id)
    if dish.order_items.exists():
        raise ValidationError({'detail': 'Cannot delete a dish present in an active order'})
    dish.delete()

@transaction.atomic()
def delete_table(table_id) -> None:
    table = Table.objects.select_for_update().get(pk=table_id)
    if Order.objects.filter(table=table).exists():
        raise ValidationError({'detail': 'Cannot delete a table which have an active order'})
    table.delete()