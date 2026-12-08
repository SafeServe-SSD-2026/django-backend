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

#TEST api/v1/restaurant/orders

def test_get_orders_as_manager_and_waiter(waiter_client,manager_client):
    mixer.blend('restaurant.order', seats=5)
    mixer.blend('restaurant.order', seats=10)

    url = reverse('orders-list')

    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 2

    result2 = manager_client.get(url)
    assert result2.status_code == status.HTTP_200_OK
    assert len(result2.data) == 2

def test_get_order_detail_as_manager_and_waiter(waiter_client,manager_client):
    order1 = mixer.blend('restaurant.order', seats=5)
    order2 = mixer.blend('restaurant.order', seats=10)

    url1 = reverse('orders-detail', args=[order1.pk])
    url2 = reverse('orders-detail', args=[order2.pk])

    result = waiter_client.get(url1)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == order1.pk

    result2 = manager_client.get(url2)
    assert result2.status_code == status.HTTP_200_OK
    assert result2.data['id'] == order2.pk

def test_total_of_order(waiter_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price='100')
    order = mixer.blend('restaurant.order', seats=5)
    order_item = mixer.blend('restaurant.orderitem', order=order, dish=dish, quantity=4)

    url = reverse('orders-detail', args=[order.pk])
    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['total'] == 400

def test_create_order_as_manager_and_waiter(waiter_client,manager_client):
    table = mixer.blend('restaurant.table', number=10)
    table2 = mixer.blend('restaurant.table', number=1)

    url = reverse('orders-list')

    result = waiter_client.post(url, {'table': table.pk, 'seats': 5})
    assert result.status_code == status.HTTP_201_CREATED

    result = manager_client.post(url, {'table': table2.pk, 'seats': 5})
    assert result.status_code == status.HTTP_201_CREATED

def test_create_order_on_table_which_already_has_an_order(waiter_client):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', table=table, seats=10)

    url = reverse('orders-list')
    result = waiter_client.post(url, {'table': table.pk, 'seats': 5})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_order_as_waiter_and_manager(waiter_client,manager_client):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', seats=10)
    url = reverse('orders-detail', args=[order.pk])

    result = waiter_client.put(url, {'table': table.pk ,'seats': 15})
    assert result.status_code == status.HTTP_200_OK
    assert result.data['seats'] == 15

    result = manager_client.put(url, {'table': table.pk, 'seats': 20})
    assert result.status_code == status.HTTP_200_OK
    assert result.data['seats'] == 20

def test_partial_update_order_as_waiter_and_manager(waiter_client,manager_client):
    order = mixer.blend('restaurant.order', seats=10)
    url = reverse('orders-detail', args=[order.pk])

    result = waiter_client.patch(url, {'seats': 15})
    assert result.status_code == status.HTTP_200_OK
    assert result.data['seats'] == 15

    result = manager_client.patch(url, {'seats': 20})
    assert result.status_code == status.HTTP_200_OK
    assert result.data['seats'] == 20

def test_update_order_table_with_a_table_which_has_already_an_orders_fail(waiter_client):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', table=table, seats=10)
    order2 = mixer.blend('restaurant.order',seats=3)

    url = reverse('orders-detail', args=[order2.pk])
    result = waiter_client.put(url, {'table': table.pk, 'seats': 8})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_partial_update_order_table_with_a_table_which_has_already_an_order_fail(waiter_client):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', table=table, seats=10)
    order2 = mixer.blend('restaurant.order', seats=3)

    url = reverse('orders-detail', args=[order2.pk])
    result = waiter_client.patch(url, {'table': table.pk})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_order_with_invalid_body(waiter_client):
    table = mixer.blend('restaurant.table', number=10)

    url = reverse('orders-list')
    result = waiter_client.post(url, {})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = waiter_client.post(url, {'seats': 5})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = waiter_client.post(url, {'table': table.pk})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_order_with_invalid_body(waiter_client):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', table=table, seats=4)

    url = reverse('orders-detail', args=[order.pk])
    result = waiter_client.put(url, {})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = waiter_client.put(url, {'seats': 5})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = waiter_client.put(url, {'table': table.pk})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_seats', [0,31])
def test_update_order_with_invalid_seats(waiter_client,invalid_seats):
    table = mixer.blend('restaurant.table', number=10)
    order = mixer.blend('restaurant.order', seats=4)
    url = reverse('orders-detail', args=[order.pk])

    result = waiter_client.put(url, {'table': table.pk, 'seats': invalid_seats})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_seats', [0,31])
def test_partial_update_order_with_invalid_seats(waiter_client,invalid_seats):
    order = mixer.blend('restaurant.order', seats=4)
    url = reverse('orders-detail', args=[order.pk])
    result = waiter_client.patch(url, {'seats': invalid_seats})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_order_with_not_existing_table(waiter_client):
    order = mixer.blend('restaurant.order', seats=4)
    url = reverse('orders-detail', args=[order.pk])
    result = waiter_client.put(url, {'table': 34, 'seats': 4})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_partial_update_order_with_not_existing_table(waiter_client):
    order = mixer.blend('restaurant.order', seats=4)
    url = reverse('orders-detail', args=[order.pk])
    result = waiter_client.patch(url, {'table': 89})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_order_with_not_existing_table(waiter_client):
    url = reverse('orders-list')
    result = waiter_client.post(url, {'table': 3, 'seats': 4})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_seats', [0,31])
def test_create_order_with_invalid_seats(waiter_client, invalid_seats):
    table = mixer.blend('restaurant.table', number=10)
    url = reverse('orders-list')
    result = waiter_client.post(url, {'table': table.pk, 'seats': invalid_seats})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_orders_resource_not_found(manager_client):
    url = reverse('orders-detail', args=['4'])

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.put(url, {'seats': 5})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.patch(url, {'seats': 5})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.delete(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

#===================#===================#===================#===================

#TEST api/v1/dishes

def test_get_dishes_as_waiter_and_manager(waiter_client,manager_client):
    mixer.blend('restaurant.dish', name='pizza', price=100)
    mixer.blend('restaurant.dish', name='pasta', price=50)

    url = reverse('dishes-list')
    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 2

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 2

def test_dish_detail_as_manager_and_waiter(waiter_client,manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)

    url = reverse('dishes-detail', args=[dish.pk])
    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == dish.pk

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == dish.pk

def test_create_dish_as_manager(manager_client):
    url = reverse('dishes-list')
    result = manager_client.post(url, {'name': 'pizza', 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_201_CREATED

def test_update_dish_not_in_an_order_as_manager(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': 'tonno', 'category': dish.category, 'price': 100, 'available': 'False'})

    assert result.status_code == status.HTTP_200_OK
    assert result.data['name'] == 'tonno'
    assert result.data['price'] == 100
    assert result.data['available'] == False

def test_partial_update_dish_not_in_an_order_as_manager(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.patch(url, {'name': 'tonno', 'price': 100})

    assert result.status_code == status.HTTP_200_OK
    assert result.data['name'] == 'tonno'
    assert result.data['price'] == 100

def test_delete_dish_not_in_an_order(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.delete(url)

    assert result.status_code == status.HTTP_204_NO_CONTENT

def test_update_dish_as_waiter(waiter_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])

    result = waiter_client.put(url, {'name': 'tonno', 'category': dish.category, 'price': 100, 'available': 'False'})
    assert result.status_code == status.HTTP_403_FORBIDDEN

    result = waiter_client.patch(url, {'name': 'tonno', 'price': 100})
    assert result.status_code == status.HTTP_403_FORBIDDEN

def test_delete_dish_as_waiter(waiter_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])

    result = waiter_client.delete(url)
    assert result.status_code == status.HTTP_403_FORBIDDEN


def test_create_dish_invalid_body(manager_client):
    url = reverse('dishes-list')
    result = manager_client.post(url, {})
    assert  result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.post(url, {'name': 'pizza'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_dish_invalid_body(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])

    result = manager_client.put(url, {})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_name', ['AA', 'A'*51, 'Pizza$'])
def test_create_dish_invalid_name(manager_client, invalid_name):
    url = reverse('dishes-list')
    result = manager_client.post(url, {'name': invalid_name, 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_name', ['AA', 'A'*51, 'Pizza$'])
def test_update_dish_invalid_name(manager_client, invalid_name):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': invalid_name, 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'name': invalid_name})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_dish_invalid_category(manager_client):
    url = reverse('dishes-list')
    result = manager_client.post(url, {'name': 'pizza', 'category': 'XXX', 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_dish_invalid_category(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': 'pizza', 'category': 'XXX', 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'category': 'XXX'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_price', [0, 100000, 'ciao'])
def test_create_dish_invalid_price(manager_client, invalid_price):
    url = reverse('dishes-list')
    result = manager_client.post(url, {'name': 'pizza', 'category': Category.FIRST_COURSE , 'price': invalid_price, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_price', [0, 100000, 'ciao'])
def test_update_dish_invalid_price(manager_client, invalid_price):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': 'pizza', 'category': Category.FIRST_COURSE , 'price': invalid_price, 'available': 'True'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'price': invalid_price})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_dish_invalid_available(manager_client):
    url = reverse('dishes-list')
    result = manager_client.post(url, {'name': 'pizza', 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'maybe'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_dish_invalid_available(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': 'pizza', 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'maybe'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

    result = manager_client.patch(url, {'available': 'may'})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_update_dish_detail_with_dish_in_an_order(manager_client):
    dish = mixer.blend('restaurant.dish', name='pizza', price=100)
    order = mixer.blend('restaurant.order', seats=5)
    order_item = mixer.blend('restaurant.orderitem', order=order, dish=dish, quantity=4)

    url = reverse('dishes-detail', args=[dish.pk])
    result = manager_client.put(url, {'name': 'ciao', 'category': Category.MAIN_COURSE, 'price': 200, 'available': 'True' })
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_dishes_resource_not_found(manager_client):
    url = reverse('dishes-detail', args=['4'])

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.put(url, {'name': 'pizza', 'category': Category.FIRST_COURSE, 'price': 500, 'available': 'True'})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.patch(url, {'name': 'ciao'})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.delete(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

#===================#===================#===================#===================


#TEST api/v1/order-items

def test_get_order_items_as_manager_and_waiter(manager_client,waiter_client):
    mixer.blend('restaurant.orderitem')
    mixer.blend('restaurant.orderitem')
    url = reverse('order-items-list')

    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 2

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert len(result.data) == 2

def test_get_order_item_detail_as_manager_and_waiter(manager_client,waiter_client):
    order_item = mixer.blend('restaurant.orderitem')
    url = reverse('order-items-detail', args=[order_item.pk])

    result = waiter_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == order_item.pk

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_200_OK
    assert result.data['id'] == order_item.pk


def test_create_order_item_which_is_not_in_an_order(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE ,price=100, available='True')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': dish.pk, 'order': order.pk, 'quantity': 4})
    assert result.status_code == status.HTTP_201_CREATED

def test_decrease_quantity_of_order_item_with_dish_not_available(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')
    order_item = mixer.blend('restaurant.orderitem', dish=dish, order=order, quantity=5)
    dish.available = False
    dish.save()

    url = reverse('order-items-detail', args=[order_item.pk])
    result = waiter_client.patch(url, {'quantity': 3})
    assert result.status_code == status.HTTP_200_OK

def test_delete_order_item_as_manager_and_waiter(waiter_client, manager_client):
    order_item = mixer.blend('restaurant.orderitem')
    order_item2 = mixer.blend('restaurant.orderitem')
    url = reverse('order-items-detail', args=[order_item.pk])
    url2 = reverse('order-items-detail', args=[order_item2.pk])

    result = waiter_client.delete(url)
    assert result.status_code == status.HTTP_204_NO_CONTENT

    result = manager_client.delete(url2)
    assert result.status_code == status.HTTP_204_NO_CONTENT

def test_create_order_item_with_invalid_body(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'quantity': 4})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_order_item_with_not_existing_dish(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': 90, 'order': order.pk, 'quantity': 4})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

def test_create_order_item_with_not_existing_order(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': dish.pk, 'order': 90, 'quantity': 4})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_quantity', [0,51,'ciao'])
def test_create_order_item_with_invalid_quantity(waiter_client,invalid_quantity):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')

    url = reverse('order-items-list')
    result = waiter_client.post(url, {'dish': dish.pk, 'order': order.pk, 'quantity': invalid_quantity})
    assert result.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.parametrize('invalid_quantity', [-1,51,'ciao'])
def test_update_order_item_with_invalid_quantity(waiter_client,invalid_quantity):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')
    order_item = mixer.blend('restaurant.orderitem', dish=dish, order=order, quantity=5)

    url = reverse('order-items-detail', args=[order_item.pk])
    result = waiter_client.patch(url, {'quantity': invalid_quantity})
    assert result.status_code == status.HTTP_400_BAD_REQUEST


def test_update_order_item_quantity_with_invalid_body(waiter_client):
    order = mixer.blend('restaurant.order', seats=5)
    dish = mixer.blend('restaurant.dish', name='pizza', category=Category.FIRST_COURSE, price=100, available='True')
    order_item = mixer.blend('restaurant.orderitem', dish=dish, order=order, quantity=5)

    url = reverse('order-items-detail', args=[order_item.pk])
    result = waiter_client.patch(url, {})
    assert result.status_code == status.HTTP_400_BAD_REQUEST


def test_order_items_resource_not_found(manager_client):
    url = reverse('order-items-detail', args=['4'])

    result = manager_client.get(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.patch(url, {'quantity': 6})
    assert result.status_code == status.HTTP_404_NOT_FOUND

    result = manager_client.delete(url)
    assert result.status_code == status.HTTP_404_NOT_FOUND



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
