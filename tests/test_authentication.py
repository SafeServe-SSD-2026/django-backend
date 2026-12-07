import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from restaurant.models import Table


pytestmark = pytest.mark.django_db
PASSWORD = 'Test-auth-password-27!'

RESTAURANT_LISTS = (
    'tables-list',
    'dishes-list',
    'orders-list',
    'order-items-list',
)
PROTECTED_READS = RESTAURANT_LISTS + ('rest_user_details',)


@pytest.fixture
def client():
    return APIClient(enforce_csrf_checks=True)


@pytest.fixture
def user():
    user = get_user_model().objects.create_user(
        username='auth-manager', password=PASSWORD,
    )
    group, _ = Group.objects.get_or_create(name='managers')
    user.groups.add(group)
    return user


@pytest.fixture
def token(user):
    return Token.objects.create(user=user, key='a' * 40)


@pytest.fixture
def session_client(client, user):
    assert client.login(username=user.get_username(), password=PASSWORD)
    return client


def csrf_headers(client):
    response = client.get(reverse('rest_framework:login'))
    assert response.status_code == status.HTTP_200_OK
    return {'HTTP_X_CSRFTOKEN': client.cookies['csrftoken'].value}


@pytest.mark.parametrize('url_name', RESTAURANT_LISTS)
def test_rejected_token_returns_401_with_token_challenge(client, url_name):
    client.credentials(HTTP_AUTHORIZATION='Token invalid-test-token')

    response = client.get(reverse(url_name))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


@pytest.mark.parametrize('url_name', PROTECTED_READS)
def test_revoked_token_is_rejected(client, token, url_name):
    key = token.key
    token.delete()
    client.credentials(HTTP_AUTHORIZATION=f'Token {key}')

    response = client.get(reverse(url_name))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


@pytest.mark.parametrize('url_name', PROTECTED_READS)
def test_valid_token_can_read(client, token, url_name):
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    response = client.get(reverse(url_name))

    assert response.status_code == status.HTTP_200_OK
    assert response.get('WWW-Authenticate') is None


def test_valid_manager_token_can_write(client, token):
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    response = client.post(reverse('tables-list'), {'number': 28})

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == {'id': Table.objects.get(number=28).pk,
                             'number': 28}


@pytest.mark.parametrize('url_name', RESTAURANT_LISTS)
def test_valid_token_without_required_group_is_forbidden(
    client, user, token, url_name,
):
    user.groups.clear()
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    response = client.get(reverse(url_name))

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.get('WWW-Authenticate') is None


def test_waiter_token_cannot_write_tables(client, user, token):
    user.groups.set([Group.objects.create(name='waiters')])
    client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    response = client.post(reverse('tables-list'), {'number': 28})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.get('WWW-Authenticate') is None
    assert not Table.objects.exists()


@pytest.mark.parametrize('url_name', PROTECTED_READS)
def test_anonymous_request_is_rejected(client, url_name):
    response = client.get(reverse(url_name))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


@pytest.mark.parametrize('url_name', PROTECTED_READS)
def test_session_without_token_can_read(session_client, url_name):
    response = session_client.get(reverse(url_name))

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.parametrize('url_name', PROTECTED_READS)
def test_invalid_token_is_not_ignored_for_valid_session(
    session_client, url_name,
):
    session_client.credentials(HTTP_AUTHORIZATION='Token invalid-test-token')

    response = session_client.get(reverse(url_name))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


@pytest.mark.parametrize('url_name', ('tables-list', 'rest_logout'))
def test_session_write_without_csrf_is_forbidden(
    session_client, token, url_name,
):
    response = session_client.post(reverse(url_name), {'number': 28})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.get('WWW-Authenticate') is None
    assert not Table.objects.exists()
    assert Token.objects.filter(key=token.key).exists()
    assert '_auth_user_id' in session_client.session


def test_session_write_with_csrf_is_allowed(session_client):
    response = session_client.post(
        reverse('tables-list'), {'number': 28},
        **csrf_headers(session_client),
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert Table.objects.get(number=28).pk == response.data['id']


def test_login_issues_token_and_session(client, user):
    response = client.post(reverse('rest_login'), {
        'username': user.get_username(), 'password': PASSWORD,
    })

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {'key': Token.objects.get(user=user).key}
    assert client.session['_auth_user_id'] == str(user.pk)
    assert client.get(reverse('tables-list')).status_code == status.HTTP_200_OK


def test_login_with_invalid_password_is_still_bad_request(client, user):
    response = client.post(reverse('rest_login'), {
        'username': user.get_username(), 'password': 'wrong-password',
    })

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.get('WWW-Authenticate') is None
    assert not Token.objects.filter(user=user).exists()
    assert '_auth_user_id' not in client.session


@pytest.mark.parametrize('use_session', (False, True))
def test_logout_revokes_token_and_clears_session(client, user, token,
                                               use_session):
    if use_session:
        assert client.login(username=user.get_username(), password=PASSWORD)
        headers = csrf_headers(client)
    else:
        headers = {'HTTP_AUTHORIZATION': f'Token {token.key}'}

    response = client.post(reverse('rest_logout'), **headers)

    assert response.status_code == status.HTTP_200_OK
    assert set(response.data) == {'detail'}
    assert not Token.objects.filter(key=token.key).exists()
    assert '_auth_user_id' not in client.session
    rejected = client.get(reverse('tables-list'),
                          HTTP_AUTHORIZATION=f'Token {token.key}')
    assert rejected.status_code == status.HTTP_401_UNAUTHORIZED
    assert rejected['WWW-Authenticate'] == 'Token'


def test_anonymous_logout_remains_successful(client):
    response = client.post(reverse('rest_logout'))

    assert response.status_code == status.HTTP_200_OK
    assert set(response.data) == {'detail'}


@pytest.mark.parametrize('url_name', ('rest_login', 'rest_logout'))
def test_auth_endpoint_rejects_invalid_token_even_with_session(
    session_client, user, token, url_name,
):
    response = session_client.post(
        reverse(url_name),
        {'username': user.get_username(), 'password': PASSWORD},
        HTTP_AUTHORIZATION='Token invalid-test-token',
        **csrf_headers(session_client),
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'
    assert Token.objects.filter(key=token.key).exists()
    assert '_auth_user_id' in session_client.session


@pytest.mark.parametrize('with_session', (False, True))
@pytest.mark.parametrize('header', ('Token', 'Token key extra'))
def test_malformed_token_header_is_rejected(
    client, user, with_session, header,
):
    if with_session:
        assert client.login(username=user.get_username(), password=PASSWORD)

    response = client.get(reverse('tables-list'), HTTP_AUTHORIZATION=header)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


def test_inactive_users_token_is_rejected(client, user, token):
    user.is_active = False
    user.save(update_fields=['is_active'])

    response = client.get(reverse('tables-list'),
                          HTTP_AUTHORIZATION=f'Token {token.key}')

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'


def test_valid_token_identity_takes_precedence_over_session(session_client):
    other_user = get_user_model().objects.create_user(username='auth-outsider')
    other_token = Token.objects.create(user=other_user, key='b' * 40)
    session_client.credentials(HTTP_AUTHORIZATION=f'Token {other_token.key}')

    details = session_client.get(reverse('rest_user_details'))
    denied = session_client.get(reverse('tables-list'))

    assert details.status_code == status.HTTP_200_OK
    assert details.data['pk'] == other_user.pk
    assert denied.status_code == status.HTTP_403_FORBIDDEN
    assert denied.get('WWW-Authenticate') is None


def test_valid_token_with_session_uses_token_authentication(
    session_client, token,
):
    response = session_client.post(reverse('tables-list'), {'number': 28},
                                   HTTP_AUTHORIZATION=f'Token {token.key}')

    assert response.status_code == status.HTTP_201_CREATED
    assert Table.objects.filter(number=28).exists()


def test_anonymous_password_change_is_rejected(client):
    response = client.post(reverse('rest_password_change'), {})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response['WWW-Authenticate'] == 'Token'
