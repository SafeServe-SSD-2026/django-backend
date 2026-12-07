from dj_rest_auth.serializers import UserDetailsSerializer
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers


class CurrentUserSerializer(UserDetailsSerializer):
    roles = serializers.SerializerMethodField()

    class Meta(UserDetailsSerializer.Meta):
        fields = (*UserDetailsSerializer.Meta.fields, 'roles')

    @swagger_serializer_method(
        serializer_or_field=serializers.ListField(
            child=serializers.CharField(), read_only=True,
        ),
    )
    def get_roles(self, user):
        role_names = ('waiters', 'managers')
        groups = set(user.groups.filter(name__in=role_names).values_list(
            'name', flat=True,
        ))
        return [role for role in role_names if role in groups]
