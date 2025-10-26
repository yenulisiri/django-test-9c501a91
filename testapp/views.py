from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CalculatorState
from .serializers import CalculatorStateSerializer

class CalculatorAPIView(APIView):
    """
    API endpoints for basic calculator operations.
    """

    def get(self, request):
        """
        Retrieve the current calculator state (result).
        """
        try:
            calculator_state = CalculatorState.objects.latest('id')
            serializer = CalculatorStateSerializer(calculator_state)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except CalculatorState.DoesNotExist:
            initial_state = CalculatorState.objects.create(result=0.0)
            serializer = CalculatorStateSerializer(initial_state)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """
        Perform a calculation and update the calculator state.
        """
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "Missing required parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            calculator_state = CalculatorState.objects.latest('id')
            current_result = calculator_state.result
        except CalculatorState.DoesNotExist:
            current_result = 0.0

        try:
            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                if num2 == 0:
                    return Response({"error": "Cannot divide by zero."}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
            elif operation == 'clear':
                result = 0.0
            else:
                return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

            new_calculator_state = CalculatorState.objects.create(result=result)
            serializer = CalculatorStateSerializer(new_calculator_state)

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
        """
        Reset the calculator state to 0.0.
        """
        try:
            CalculatorState.objects.create(result=0.0)  # Create a new state with result 0.0
            return Response({"message": "Calculator state cleared successfully."}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)