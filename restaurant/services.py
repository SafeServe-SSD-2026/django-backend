from django.db import transaction
from django.db.models import Model
from rest_framework.exceptions import ValidationError

from restaurant.models import Dish, Table, Order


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