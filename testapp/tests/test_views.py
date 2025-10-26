from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import CalculatorState


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')

    def test_get_endpoint_success(self):
        CalculatorState.objects.create(result=100.0)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 100.0)

    def test_get_endpoint_no_state_exists(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.count(), 1)  # A new state should be created

    def test_post_add_success(self):
        data = {'operation': 'add', 'num1': 5.75, 'num2': 3.25}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 9.0)
        self.assertEqual(CalculatorState.objects.latest('id').result, 9.0)

    def test_post_subtract_success_negative_numbers(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': -4.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 14.5)
        self.assertEqual(CalculatorState.objects.latest('id').result, 14.5)

    def test_post_invalid_operation(self):
        data = {'operation': 'invalid', 'num1': 10, 'num2': 5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation.')

    def test_post_missing_parameters(self):
        data = {'operation': 'add', 'num1': 10}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing operation or numbers.')

    def test_post_invalid_number_format(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format.')

    def test_post_divide_by_zero(self):
        data = {'operation': 'divide', 'num1': 10, 'num2': 0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')

    def test_delete_endpoint_success(self):
        CalculatorState.objects.create(result=100.0)
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.count(), 1)
        self.assertEqual(CalculatorState.objects.latest('id').result, 0.0)

    def test_multiplication(self):
        data = {'operation': 'multiply', 'num1': 5.5, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 11.0)
        self.assertEqual(CalculatorState.objects.latest('id').result, 11.0)

    def test_multiplication_by_zero(self):
        data = {'operation': 'multiply', 'num1': -7.25, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.latest('id').result, 0.0)

    def test_division_positive(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(CalculatorState.objects.latest('id').result, 5.0)

    def test_division_negative(self):
        data = {'operation': 'divide', 'num1': -7.5, 'num2': 2.5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -3.0)
        self.assertEqual(CalculatorState.objects.latest('id').result, -3.0)

    def test_float_precision_addition(self):
        data = {'operation': 'add', 'num1': 0.1, 'num2': 0.2}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.30000000000000004)
        self.assertEqual(CalculatorState.objects.latest('id').result, 0.30000000000000004)