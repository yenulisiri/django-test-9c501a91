from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import CalculatorState
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_url = reverse('calculator')

    def test_get_endpoint_success(self):
        """Test GET request to calculator endpoint when a state exists."""
        CalculatorState.objects.create(result=50.0)
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 50.0)

    def test_get_endpoint_no_state_exists(self):
        """Test GET request to calculator endpoint when no state exists (should initialize)."""
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.count(), 1)

    def test_post_add_success(self):
        """Test POST request to add two numbers successfully (P-ADD-001, P-ADD-002)."""
        data = {'operation': 'add', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.7)

        data = {'operation': 'add', 'num1': -7.3, 'num2': 7.3}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

        data = {'operation': 'add', 'num1': 0.0, 'num2': 12.34}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 12.34)

    def test_post_subtract_success(self):
        """Test POST request to subtract two numbers successfully (FR-002-POS-001, FR-002-POS-002)."""
        data = {'operation': 'subtract', 'num1': 15.7, 'num2': 3.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 12.5)

        data = {'operation': 'subtract', 'num1': -5.0, 'num2': 3.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -8.5)

        data = {'operation': 'subtract', 'num1': 0.0, 'num2': -7.1}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.1)

    def test_post_multiply_success(self):
        """Test POST request to multiply two numbers successfully (TC-MULT-001, TC-MULT-002)."""
        data = {'operation': 'multiply', 'num1': 10.5, 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 21.0)

        data = {'operation': 'multiply', 'num1': -5.5, 'num2': 0.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_divide_success(self):
        """Test POST request to divide two numbers successfully (FR-004-POS-001, FR-004-POS-002)."""
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 4.0)

        data = {'operation': 'divide', 'num1': 0.0, 'num2': 7.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_division_by_zero(self):
        """Test POST request to divide by zero (FR-004-NEG-001)."""
        data = {'operation': 'divide', 'num1': 15.0, 'num2': 0.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero", str(response.data))

    def test_post_clear_success(self):
        """Test POST request to clear the calculator (FR-006)."""
        CalculatorState.objects.create(result=123.45)
        data = {'operation': 'clear', 'num1': 0, 'num2': 0}  # num1 and num2 are not really used
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_invalid_operation(self):
        """Test POST request with an invalid operation."""
        data = {'operation': 'invalid', 'num1': 10.0, 'num2': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid operation", str(response.data))

    def test_post_missing_parameters(self):
        """Test POST request with missing parameters (N-ADD-002, FR-004-NEG-002, TC-MULT-004, FR-002-NEG-002)."""
        data = {'operation': 'add', 'num1': 10.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Missing required parameters", str(response.data))

        data = {}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Missing required parameters", str(response.data))

    def test_post_invalid_number_format(self):
        """Test POST request with invalid number format (N-ADD-001, FR-002-NEG-001, TC-MULT-003, TC-FR-009-004)."""
        data = {'operation': 'add', 'num1': 'abc', 'num2': 5.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid number format", str(response.data))

        data = {'operation': 'add', 'num1': 10.5, 'num2': True}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid number format", str(response.data))

    def test_delete_endpoint_success(self):
        """Test DELETE request to clear the calculator."""
        CalculatorState.objects.create(result=50.0)
        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)  # HTTP 204 is correct for DELETE

        latest_state = CalculatorState.objects.latest('id')
        self.assertEqual(latest_state.result, 0.0)

    def test_fr005_store_and_retrieve_initial(self):
      """Tests for the Requirement 5 where last result is tracked"""
      data = {'operation': 'add', 'num1': 10, 'num2': 5}
      response = self.client.post(self.calculator_url, data)
      self.assertEqual(response.status_code, status.HTTP_201_CREATED)
      self.assertEqual(response.data['result'], 15.0)
      response_get = self.client.get(self.calculator_url)
      self.assertEqual(response_get.status_code, status.HTTP_200_OK)
      self.assertEqual(response_get.data['result'], 15.0)

    def test_fr005_update_stored_result(self):
      """Tests for the Requirement 5 where last result is tracked"""
      CalculatorState.objects.create(result=5.0)

      data = {'operation': 'multiply', 'num1': 4, 'num2': 3}
      response = self.client.post(self.calculator_url, data)
      self.assertEqual(response.status_code, status.HTTP_201_CREATED)
      self.assertEqual(response.data['result'], 12.0)
      response_get = self.client.get(self.calculator_url)
      self.assertEqual(response_get.status_code, status.HTTP_200_OK)
      self.assertEqual(response_get.data['result'], 12.0)