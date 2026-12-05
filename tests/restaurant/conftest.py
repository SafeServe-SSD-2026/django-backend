import pytest

from rest_framework.test import APIClient
from django.contrib.auth.models import Group, User


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def manager_client(db):
    group, _ = Group.objects.get_or_create(name='managers')
    user = User.objects.create_user(username='manager', password='Ciaociao1!')
    user.groups.add(group)
    client = APIClient()
    client.force_authenticate(user=user)
    return client

@pytest.fixture
def waiter_client(db):
    group, _ = Group.objects.get_or_create(name='waiters')
    user = User.objects.create_user(username='waiter', password='Ciaociao1!')
    user.groups.add(group)
    client = APIClient()
    client.force_authenticate(user=user)
    return client