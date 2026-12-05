import pytest
from django.db.models import ProtectedError

from mixer.backend.django import mixer
from django.core.exceptions import ValidationError

from restaurant.models import Table, OrderItem


@pytest.mark.django_db
@pytest.mark.parametrize('invalid_number',[0,100])
def test_table_invalid_number(invalid_number):
    table = mixer.blend('restaurant.table', number=invalid_number)
    with pytest.raises(ValidationError):
        table.full_clean()

@pytest.mark.django_db
def test_table_valid():
    table = mixer.blend('restaurant.table', number = 1)
    table.full_clean()
    table.save()

    assert table.pk is not None

@pytest.mark.django_db
def test_order_valid():
    order = mixer.blend('restaurant.order', seats=1)
    order.full_clean()
    order.save()

    assert order.pk is not None

@pytest.mark.django_db
@pytest.mark.parametrize('invalid_seats', [0,31])
def test_order_invalid_seats(invalid_seats):
    order = mixer.blend('restaurant.order', seats=invalid_seats)
    with pytest.raises(ValidationError):
        order.full_clean()

@pytest.mark.django_db
def test_deleting_a_table_with_an_order():
    order = mixer.blend('restaurant.order', seats=1)
    with pytest.raises(ProtectedError):
        order.table.delete()

@pytest.mark.django_db
def test_order_total_computation():
    order = mixer.blend('restaurant.order', seats=10)
    order_item = mixer.blend('restaurant.orderitem', order=order, dish__price=100, quantity=2)
    order_item = mixer.blend('restaurant.orderitem', order=order, dish__price=300, quantity=1)

    assert order.total == 500

@pytest.mark.django_db
@pytest.mark.parametrize('valid_name', ['pizza', 'Pizza', 'Piz', 'Piz0', '035', 'pizza-rossa', 'A'*50, 'pizza rossa', 'pizza dell\'orso'])
def test_dish_valid_name(valid_name):
    dish = mixer.blend('restaurant.dish', name = valid_name)
    dish.full_clean()
    dish.save()
    assert dish.pk is not None

@pytest.mark.django_db
@pytest.mark.parametrize('valid_price', [1,99999])
def test_dish_valid_price(valid_price):
    dish = mixer.blend('restaurant.dish', name='pizza' ,price=valid_price)
    dish.full_clean()
    dish.save()
    assert dish.pk is not None

@pytest.mark.django_db
@pytest.mark.parametrize('invalid_name', ['AA','A'*51, 'Pizz$'])
def test_dish_invalid_name(invalid_name):
    dish = mixer.blend('restaurant.dish', name = invalid_name)
    with pytest.raises(ValidationError):
        dish.full_clean()

@pytest.mark.django_db
@pytest.mark.parametrize('invalid_price', [0,100000])
def test_dish_invalid_price(invalid_price):
    dish = mixer.blend('restaurant.dish', name='pizza' ,price=invalid_price)
    with pytest.raises(ValidationError):
        dish.full_clean()

@pytest.mark.django_db
@pytest.mark.parametrize('valid_quantity', [1,50])
def test_order_item_valid(valid_quantity):
    order_item = mixer.blend('restaurant.orderitem', quantity=valid_quantity)
    order_item.full_clean()
    order_item.save()

@pytest.mark.django_db
@pytest.mark.parametrize('invalid_quantity', [0,51])
def test_order_item_invalid_quantity(invalid_quantity):
    order_item = mixer.blend('restaurant.orderitem', quantity=invalid_quantity)
    with pytest.raises(ValidationError):
        order_item.full_clean()

@pytest.mark.django_db
def test_deleting_dish_in_a_order_item():
    order_item = mixer.blend('restaurant.orderitem', quantity=5)
    with pytest.raises(ProtectedError):
        order_item.dish.delete()

@pytest.mark.django_db
def test_deleting_order_delete_orderitems():
    order_item = mixer.blend('restaurant.orderitem', quantity=5)
    item_id = order_item.pk

    order_item.order.delete()
    assert not OrderItem.objects.filter(pk=item_id).exists()