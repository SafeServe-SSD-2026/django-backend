from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from restaurant.models import Table, Order, OrderItem, Dish
from restaurant.permissions import IsManagerOrWaiterReadonly, IsManagerOrWaiterNoDelete, IsManagerOrWaiter
from restaurant.serializers import TableSerializer, OrderSerializer, DishSerializer, OrderItemSerializer, \
    OrderItemUpdateSerializer, OrderWriteSerializer
from restaurant.services import delete_table, delete_dish, update_dish


# Create your views here.

class TableViewSet(viewsets.ModelViewSet):
    permission_classes = [IsManagerOrWaiterReadonly]
    queryset = Table.objects.all()
    serializer_class = TableSerializer

    def perform_destroy(self, instance):
        delete_table(table_id=instance.pk)

class DishViewSet(viewsets.ModelViewSet):
    permission_classes = [IsManagerOrWaiterReadonly]
    queryset = Dish.objects.all()
    serializer_class = DishSerializer

    def perform_update(self, serializer):
        #Se il dish è in un ordeine non permettiamo modifica dei dettagli (prezzo, nome), ma solo disponibilità
        serializer.instance = update_dish(dish_id=serializer.instance.pk,validated_data=serializer.validated_data)

    def perform_destroy(self, instance):
        delete_dish(dish_id=instance.pk)


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsManagerOrWaiterNoDelete]
    queryset = Order.objects.prefetch_related('items__dish')

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return OrderWriteSerializer
        return OrderSerializer

class OrderItemViewSet(viewsets.ModelViewSet):
    permission_classes = [IsManagerOrWaiter]
    queryset = OrderItem.objects.select_related('dish', 'order')
    #Non permettiamo la put. Possiamo solo modificare la quantità.
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_serializer_class(self):
        if self.action == 'partial_update':
            return OrderItemUpdateSerializer
        return OrderItemSerializer

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_quantity = serializer.validated_data['quantity']

        with transaction.atomic():
            # Se quantity è 0 rimuoviamo l'item
            item = get_object_or_404(OrderItem.objects.select_for_update().select_related('dish'),pk=instance.pk,)
            if new_quantity == 0:
                item.delete()
                return Response(status=status.HTTP_204_NO_CONTENT)

            if new_quantity > item.quantity and not item.dish.available:
                raise ValidationError({'dish': 'Dish not available to increase quantity.'})

            item.quantity = new_quantity
            item.save(update_fields=['quantity'])

        return Response(OrderItemSerializer(item).data, status=status.HTTP_200_OK)