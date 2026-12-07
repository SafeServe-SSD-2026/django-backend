import pytest
from django.contrib.auth.models import Group, User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def client_for(*groups):
    user = User.objects.create_user(username='user', password='Ciaociao1!')
    for name in groups:
        group, _ = Group.objects.get_or_create(name=name)
        user.groups.add(group)
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.mark.parametrize('groups, role', [
    (['managers'], 'manager'),
    (['waiters'], 'waiter'),
    ([], None),
    (['managers', 'waiters'], 'manager'),
])
def test_user_details_include_the_role(groups, role):
    response = client_for(*groups).get(reverse('rest_user_details'))

    assert response.status_code == status.HTTP_200_OK
    assert response.data['username'] == 'user'
    assert response.data['role'] == role


def test_role_cannot_be_changed_through_the_api():
    client = client_for('waiters')

    response = client.patch(reverse('rest_user_details'), {'role': 'manager'}, format='json')

    assert response.status_code == status.HTTP_200_OK
    assert response.data['role'] == 'waiter'
    assert not User.objects.get(username='user').groups.filter(name='managers').exists()


def test_anonymous_user_gets_401():
    response = APIClient().get(reverse('rest_user_details'))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
