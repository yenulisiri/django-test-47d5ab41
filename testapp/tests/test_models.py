from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import CalculatorState


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculator_state_creation(self):
        state = CalculatorState.objects.create(result=10.5)
        self.assertEqual(state.result, 10.5)

    def test_calculator_state_str_representation(self):
        state = CalculatorState.objects.create(result=25.0)
        self.assertEqual(str(state), "Current Result: 25.0")