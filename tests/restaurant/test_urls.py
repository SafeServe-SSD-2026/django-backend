import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.status import HTTP_403_FORBIDDEN, HTTP_200_OK, HTTP_204_NO_CONTENT

from restaurant.models import Category

from mixer.backend.django import mixer

#TEST api/v1/restaurant/tables

def test_get_tables_as_manager_and_waiter(waiter_client,manager_client):
    table = mixer.blend('restaurant.table', number = 23)
    url = reverse('tables-list')
    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 1

    result2 = manager_client.get(url)
    assert result2.status_code == status.HTTP_200_OK
    assert len(result2.data) == 1

def test_get_table_detail_as_manager_and_waiter(waiter_client,manager_client):
    table = mixer.blend('restaurant.table', number=23)
    url = reverse('tables-detail', args=[table.pk])

    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == table.pk

    result2 = manager_client.get(url)
    assert result2.status_code == status.HTTP_200_OK
    assert result2.data['id'] == table.pk

def test_post_table_valid_as_manager(manager_client):
    url = reverse('tables-list')
    result = manager_client.post(url, {'number': 28})
    assert result.status_code == status.HTTP_201_CREATED

def test_post_table_not_valid_as_waiter(waiter_client):
    url = reverse('tables-list')
    result = waiter_client.post(url, {'number': 28})
    assert result.status_code == status.HTTP_403_FORBIDDEN

def test_put_table_as_manager(manager_client):
    table = mixer.blend('restaurant.table', number = 15)
    url = reverse('tables-detail', args=[table.pk])
    result = manager_client.put(url, {'number': 45})
    assert result.status_code == HTTP_200_OK
    assert result.data['number'] == 45

def test_put_table_as_waiter_forbidden(waiter_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-detail', args=[table.pk])
    result = waiter_client.put(url, {'number': 45})
    assert result.status_code == HTTP_403_FORBIDDEN

def test_patch_table_as_manager(manager_client):
    table = mixer.blend('restaurant.table', number = 15)
    url = reverse('tables-detail', args=[table.pk])
    result = manager_client.patch(url, {'number': 45})
    assert result.status_code == HTTP_200_OK
    assert result.data['number'] == 45

def test_patch_table_as_waiter_forbidden(waiter_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-detail', args=[table.pk])
    result = waiter_client.patch(url, {'number': 45})
    assert result.status_code == HTTP_403_FORBIDDEN

def test_delete_table_as_manager(manager_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-detail', args=[table.pk])
    result = manager_client.delete(url)
    assert result.status_code == HTTP_204_NO_CONTENT

def test_delete_table_as_waiter_forbidden(waiter_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-detail', args=[table.pk])
    result = waiter_client.delete(url)
    assert result.status_code == HTTP_403_FORBIDDEN

def test_resource_not_found(manager_client):
    url = reverse('tables-detail', args=['4'])

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.put(url, {'number': 5})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.patch(url, {'number': 5})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.delete(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

#Validation tests
@pytest.mark.parametrize('invalid_value', [0,100,'ciao',-1])
def test_create_table_not_valid(invalid_value,manager_client):
    url = reverse('tables-list')
    result = manager_client.post(url,{'number': invalid_value})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_value', [0,100,'ciao',-1])
def test_update_table_not_valid(invalid_value,manager_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-detail', args=[table.pk])

    result = manager_client.put(url, {'number': invalid_value})
    assert result.status_code == status.HTTP_400_BAD_REQUEST
    result = manager_client.put(url, {})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'number': invalid_value})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_a_table_with_number_already_present(manager_client):
    table = mixer.blend('restaurant.table', number=15)
    url = reverse('tables-list')
    result = manager_client.post(url, {'number': 15})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_a_table_with_number_already_present(manager_client):
    table = mixer.blend('restaurant.table', number=15)
    table2 = mixer.blend('restaurant.table', number=30)
    url = reverse('tables-detail', args=[table2.pk])

    result = manager_client.put(url, {'number': 15})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'number': 15})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

#===================#===================#===================#===================

@pytest.mark.parametrize('url_name', ['tables-list', 'dishes-list', 'orders-list', 'order-items-list'])
def test_anonymous_user_requires_authentication(api_client, url_name):
    result = api_client.get(reverse(url_name))
    assert result.status_code == status.HTTP_401_UNAUTHORIZED
    assert result['WWW-Authenticate'] == 'Token'

def test_waiter_can_read_tables_and_dishes_but_cannot_create(waiter_client):
    assert waiter_client.get(reverse('tables-list')).status_code == status.HTTP_200_OK
    assert waiter_client.get(reverse('dishes-list')).status_code == status.HTTP_200_OK

    result_table = waiter_client.post(reverse('tables-list'), {'number': 5})
    assert result_table.status_code == status.HTTP_403_FORBIDDEN

    result_dish = waiter_client.post(reverse('dishes-list'), {'name': 'Pizza', 'category': Category.FIRST_COURSE, 'price': 1000, 'available': 'True'})
    assert result_dish.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_waiter_cannot_delete_order_but_manager_can(waiter_client,manager_client):
    order = mixer.blend('restaurant.order', seats = 5)
    assert waiter_client.delete(reverse('orders-detail', args=[order.pk])).status_code == HTTP_403_FORBIDDEN
    assert manager_client.delete(reverse('orders-detail', args=[order.pk])).status_code == HTTP_204_NO_CONTENT

@pytest.mark.django_db
def test_deleting_table_and_dish_returns_400_if_cannot_delete(manager_client):
    table = mixer.blend('restaurant.table', number=1)
    order = mixer.blend('restaurant.order', table=table, seats=10)

    url = reverse('tables-detail', args=[table.pk])
    assert manager_client.delete(url).status_code == status.HTTP_400_BAD_REQUEST

    dish = mixer.blend('restaurant.dish', name='pizza', price='100')
    order_item = mixer.blend('restaurant.orderitem', dish=dish, quantity=3)
    url = reverse('dishes-detail', args=[dish.pk])
    assert manager_client.delete(url).status_code == status.HTTP_400_BAD_REQUEST

def test_put_not_allowed_on_order_item(waiter_client):
    order_item = mixer.blend('restaurant.orderitem', quantity=3)
    url = reverse('order-items-detail', args=[order_item.pk])
    assert waiter_client.put(url, {'quantity': 3}).status_code == status.HTTP_405_METHOD_NOT_ALLOWED

def test_cannot_add_unavailable_dish_to_order_item(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', price='100', available='False')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': dish.pk, 'quantity': 5, 'order': order.pk})

    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_post_on_order_item_already_present_update_quantity_and_checks_limit(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', price='100', available='True')
    order_item = mixer.blend('restaurant.orderitem', quantity=2, dish=dish, order=order)

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': dish.pk, 'quantity': 5, 'order': order.pk})
    assert result.data['quantity'] == 7

    result2 = waiter_client.post(url, {'dish': dish.pk, 'quantity': 44, 'order': order.pk})
    assert result2.status_code == status.HTTP_400_BAD_REQUEST


def test_patch_on_order_items_block_if_quantity_exceed_or_dish_not_available(waiter_client, manager_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', price='100', available='True')
    order_item = mixer.blend('restaurant.orderitem', quantity=2, dish=dish, order=order)

    url = reverse('order-items-detail', args=[order_item.pk])
    result = waiter_client.patch(url, {'quantity': 51})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    url_dish = reverse('dishes-detail', args=[dish.pk])
    result_dish = manager_client.patch(url_dish, {'available': 'False'})
    assert result_dish.status_code == status.HTTP_200_OK

    result2 = waiter_client.patch(url, {'quantity': 3})
    assert result2.status_code == status.HTTP_400_BAD_REQUEST

def test_patch_on_dish_detail_while_is_in_an_orderitem(manager_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', price='100', available='True')
    order_item = mixer.blend('restaurant.orderitem', quantity=2, dish=dish, order=order)

    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.patch(url, {'name': 'new_name', 'price': 500})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_patch_on_order_item_quantity_0_delete_item_or_update_quantity(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', price='100', available='True')
    order_item = mixer.blend('restaurant.orderitem', quantity=2, dish=dish, order=order)

    url = reverse('order-items-detail', args=[order_item.pk])

    result = waiter_client.patch(url, {'quantity': 5})
    assert result.data['quantity'] == 5

    result2 = waiter_client.patch(url, {'quantity': 0})
    assert result2.status_code == status.HTTP_204_NO_CONTENT
