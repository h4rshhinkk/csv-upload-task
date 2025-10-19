from django.shortcuts import render
import csv
import io
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from .models import User
from .serializers import UserSerializer
# Create your views here.

class UploadCSVView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request, *args, **kwargs):
        file = request.FILES.get('file')

        if not file:
            return Response({"error": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)
        if not file.name.endswith('.csv'):
            return Response({"error": "Only .csv files are allowed."}, status=status.HTTP_400_BAD_REQUEST)

        decoded_file = file.read().decode('utf-8')
        io_string = io.StringIO(decoded_file)
        reader = csv.DictReader(io_string)

        success_count = 0
        failed_count = 0
        errors = []

        for index, row in enumerate(reader, start=1):
            serializer = UserSerializer(data=row)
            if serializer.is_valid():
                email = serializer.validated_data['email']
                if not User.objects.filter(email=email).exists():
                    serializer.save()
                    success_count += 1
                else:
                    failed_count += 1
                    errors.append({
                        "row": index,
                        "email": email,
                        "error": "Duplicate email skipped."
                    })
            else:
                failed_count += 1
                errors.append({
                    "row": index,
                    "errors": serializer.errors
                })

        response_data = {
            "total_records": success_count + failed_count,
            "success_count": success_count,
            "failed_count": failed_count,
            "errors": errors
        }

        return Response(response_data, status=status.HTTP_200_OK)
