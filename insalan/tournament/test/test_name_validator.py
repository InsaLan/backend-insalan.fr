"""Name Validator Module Tests"""

from django.test import TestCase

from insalan.tournament.models.name_validator import (
    AgeofEmpiresNameValidator
)

# Name Validator Class Tests
class NameValidatorTestCase(TestCase):
    """NameValidator Unit Test Class"""

    def test_get_aoe_name(self) -> None:
        data = {"profile_id": 10758797}
        self.assertEqual(AgeofEmpiresNameValidator.validate_name("Hera"), data)
        self.assertEqual(AgeofEmpiresNameValidator.update_name("overriden", data), "Hera")

    def test_get_aoe_name_not_found(self) -> None:
        user: str = "Hopefully-this-username-will-not-be-taken-anytime-soon123456"
        self.assertEqual(AgeofEmpiresNameValidator.validate_name(user), None)
