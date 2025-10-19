from django.test import TestCase
from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import User
# Create your tests here.

class UploadCSVTests(APITestCase):
    def test_upload_valid_csv(self):
        csv_content = b"name,email,age\nJohn,john@gmail.com,30\n"
        file = SimpleUploadedFile("test.csv", csv_content, content_type="text/csv")

        response = self.client.post(reverse('upload-csv'), {'file': file})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success_count'], 1)
        self.assertEqual(response.data['failed_count'], 0)
        self.assertEqual(User.objects.count(), 1)

    def test_upload_invalid_csv(self):
        csv_content = b"name,email,age\n,invalidemail,200\n"
        file = SimpleUploadedFile("invalid.csv", csv_content, content_type="text/csv")

        response = self.client.post(reverse('upload-csv'), {'file': file})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(User.objects.count(), 0)
        self.assertEqual(response.data['success_count'], 0)
        self.assertEqual(response.data['failed_count'], 1)
        self.assertEqual(len(response.data['errors']), 1)

    def test_duplicate_email_skipped(self):
        User.objects.create(name="Existing", email="john@example.com", age=30)

        csv_content = b"name,email,age\nJohn,john@example.com,30\nNew User,new@example.com,22\n"
        file = SimpleUploadedFile("duplicate.csv", csv_content, content_type="text/csv")

        response = self.client.post(reverse('upload-csv'), {'file': file})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(User.objects.count(), 2)
        self.assertEqual(response.data['success_count'], 1)
        self.assertEqual(response.data['failed_count'], 1)