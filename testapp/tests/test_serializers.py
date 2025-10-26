from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import CalculatorState
from testapp.serializers import CalculatorStateSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=42.0)

    def test_serializer_valid_data(self):
        data = {'result': 123.45}
        serializer = CalculatorStateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.assertEqual(CalculatorState.objects.count(), 2)
        new_state = CalculatorState.objects.latest('id')
        self.assertEqual(new_state.result, 123.45)

    def test_serializer_read_only_fields(self):
        data = {'id': 999, 'result': 50.0}
        serializer = CalculatorStateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        state = serializer.save()  # Test that id is ignored.
        self.assertNotEqual(state.id, 999)
        self.assertEqual(state.result, 50.0)

    def test_serializer_data_representation(self):
        serializer = CalculatorStateSerializer(self.calculator_state)
        expected_data = {'id': self.calculator_state.id, 'result': 42.0}
        self.assertEqual(serializer.data, expected_data)