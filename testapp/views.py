from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CalculatorState
from .serializers import CalculatorStateSerializer
from rest_framework import permissions
import logging

logger = logging.getLogger(__name__)

class CalculatorAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        """Retrieves the current calculator state (result)."""
        try:
            state = CalculatorState.objects.latest('id')
            serializer = CalculatorStateSerializer(state)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except CalculatorState.DoesNotExist:
            initial_state = CalculatorState.objects.create(result=0.0)
            serializer = CalculatorStateSerializer(initial_state)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            logger.exception("Error retrieving calculator state: %s", e)
            return Response({"error": "Failed to retrieve calculator state."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def post(self, request):
        """Performs a calculation and updates the calculator state."""
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "Missing operation or numbers."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            try:
                latest_state = CalculatorState.objects.latest('id')
                current_result = latest_state.result
            except CalculatorState.DoesNotExist:
                current_result = 0.0  # Default if no state exists

            if operation == 'add':
                result = num1 + num2
                display_op = "+"
            elif operation == 'subtract':
                result = num1 - num2
                display_op = "-"
            elif operation == 'multiply':
                result = num1 * num2
                display_op = "*"
            elif operation == 'divide':
                if num2 == 0:
                    return Response({"error": "Cannot divide by zero."}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
                display_op = "/"
            else:
                return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

            new_state = CalculatorState.objects.create(result=result)
            serializer = CalculatorStateSerializer(new_state)

            display_string = f"{num1} {display_op} {num2} = {result}"
            return Response({"message": display_string, "result": serializer.data['result']}, status=status.HTTP_200_OK)

        except Exception as e:
            logger.exception("Error performing calculation: %s", e)
            return Response({"error": "Failed to perform calculation."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def delete(self, request):
        """Resets the calculator state to 0.0."""
        try:
            CalculatorState.objects.all().delete()
            new_state = CalculatorState.objects.create(result=0.0)
            serializer = CalculatorStateSerializer(new_state)
            return Response({"message": "Calculator state reset to 0.0", "result": serializer.data['result']}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.exception("Error resetting calculator state: %s", e)
            return Response({"error": "Failed to reset calculator state."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)