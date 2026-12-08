import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from dj_rest_auth.serializers import UserDetailsSerializer
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient


pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return get_user_model().objects.create_user(
        username='current-user', email='original@example.invalid',
        first_name='Original', last_name='Profile',
    )


@pytest.fixture
def client(user):
    client = APIClient(enforce_csrf_checks=True)
    token = Token.objects.create(user=user)
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
    return client


def set_groups(user, names):
    user.groups.set([
        Group.objects.get_or_create(name=name)[0] for name in names
    ])


@pytest.mark.parametrize(('groups', 'staff', 'superuser', 'expected'), [
    (['waiters'], False, False, ['waiters']),
    (['managers'], False, False, ['managers']),
    (['managers', 'waiters'], False, False, ['waiters', 'managers']),
    ([], False, False, []),
    (['unrelated'], False, False, []),
    (['unrelated', 'waiters', 'managers', 'other'], False, False,
     ['waiters', 'managers']),
    (['unrelated', 'managers'], False, False, ['managers']),
    (['unrelated', 'waiters'], False, False, ['waiters']),
    ([], True, False, []),
    (['unrelated'], True, True, []),
    ([], False, True, []),
])
def test_current_user_roles(client, user, groups, staff, superuser, expected):
    set_groups(user, groups)
    user.is_staff = staff
    user.is_superuser = superuser
    user.save(update_fields=['is_staff', 'is_superuser'])

    response = client.get('/api/v1/auth/user/')

    assert response.status_code == 200
    assert response.data['roles'] == expected
    assert response.data == {
        **UserDetailsSerializer(user).data, 'roles': expected,
    }


def test_roles_follow_current_identity_and_persisted_groups(client, user):
    set_groups(user, ['waiters'])
    other = get_user_model().objects.create_user(username='other-user')
    set_groups(other, ['managers'])
    other_token = Token.objects.create(user=other)
    other_client = APIClient()
    other_client.credentials(HTTP_AUTHORIZATION=f'Token {other_token.key}')
    url = reverse('rest_user_details')

    first = client.get(url)
    second = other_client.get(url)
    assert first.data['pk'] == user.pk
    assert first.data['roles'] == ['waiters']
    assert second.data['pk'] == other.pk
    assert second.data['roles'] == ['managers']

    set_groups(user, ['managers'])
    assert client.get(url).data['roles'] == ['managers']
    user.groups.clear()
    assert client.get(url).data['roles'] == []
    assert other_client.get(url).data['roles'] == ['managers']


@pytest.mark.parametrize('credentials', ['anonymous', 'invalid', 'revoked'])
def test_current_user_requires_valid_authentication(user, credentials):
    client = APIClient()
    if credentials == 'revoked':
        token = Token.objects.create(user=user)
        key = token.key
        token.delete()
        client.credentials(HTTP_AUTHORIZATION=f'Token {key}')
    elif credentials == 'invalid':
        client.credentials(HTTP_AUTHORIZATION='Token invalid-test-token')

    response = client.get(reverse('rest_user_details'))

    assert response.status_code == 401
    assert response['WWW-Authenticate'] == 'Token'


@pytest.mark.parametrize('method', ['put', 'patch'])
@pytest.mark.parametrize('roles', [
    ['managers'], ['waiters', 'managers', 'managers'],
    'managers', {'managers': True}, None, 42, [None, {}, 1],
])
def test_profile_updates_cannot_escalate_privileges(client, user, method,
                                                  roles):
    set_groups(user, ['waiters', 'unrelated'])
    original_groups = set(user.groups.values_list('pk', flat=True))
    manager, _ = Group.objects.get_or_create(name='managers')
    payload = {
        'username': 'updated-user', 'first_name': 'Updated',
        'last_name': 'Person', 'email': 'changed@example.invalid',
        'pk': user.pk + 100, 'roles': roles, 'groups': [manager.pk],
        'is_staff': True, 'is_superuser': True, 'user_permissions': [1],
    }

    response = getattr(client, method)(
        reverse('rest_user_details'), payload, format='json',
    )

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.username == 'updated-user'
    assert user.first_name == 'Updated'
    assert user.last_name == 'Person'
    assert user.email == 'original@example.invalid'
    assert not user.is_staff
    assert not user.is_superuser
    assert set(user.groups.values_list('pk', flat=True)) == original_groups
    assert not user.user_permissions.exists()
    assert response.data == {
        **UserDetailsSerializer(user).data, 'roles': ['waiters'],
    }
    assert client.get(reverse('rest_user_details')).data == response.data
    denied = client.post(reverse('tables-list'), {'number': 28})
    assert denied.status_code == 403
    assert denied.get('WWW-Authenticate') is None


@pytest.mark.parametrize('method', ['put', 'patch'])
def test_inherited_username_validation_is_preserved(client, user, method):
    response = getattr(client, method)(
        reverse('rest_user_details'), {'username': 'invalid username!'},
        format='json',
    )

    assert response.status_code == 400
    assert 'username' in response.data
    user.refresh_from_db()
    assert user.username == 'current-user'


def test_openapi_current_user_roles_are_read_only_string_array(client):
    response = client.get(
        reverse('schema-json', kwargs={'format': 'json'}),
        HTTP_ACCEPT='application/json',
    )

    assert response.status_code == 200
    schema = response.data
    path = next(path for path in schema['paths']
                if path.endswith('/auth/user/'))
    details = schema['paths'][path]['get']['responses']['200']['schema']
    definition = schema['definitions'][details['$ref'].split('/')[-1]]
    roles = definition['properties']['roles']
    assert roles['type'] == 'array'
    assert roles['items']['type'] == 'string'
    assert roles['readOnly'] is True
