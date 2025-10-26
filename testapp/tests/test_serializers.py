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
        self.calculator_state = CalculatorState.objects.create(result=5.0)

    def test_calculator_state_serializer_valid_data(self):
        """Test CalculatorStateSerializer with valid data."""
        data = {'result': 10.0}
        serializer = CalculatorStateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['result'], 10.0)

    def test_calculator_state_serializer_invalid_data(self):
        """Test CalculatorStateSerializer with invalid data (e.g., string for result)."""
        data = {'result': 'invalid'}
        serializer = CalculatorStateSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('result', serializer.errors)

    def test_calculator_state_serializer_read_only_fields(self):
        """Test that 'id' field is read-only."""
        data = {'id': 999, 'result': 10.0}
        serializer = CalculatorStateSerializer(instance=self.calculator_state, data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.assertNotEqual(self.calculator_state.id, 999)  # id should not be updated