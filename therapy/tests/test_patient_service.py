"""Unit tests for patient_service."""

from django.test import TestCase

from therapy.services import patient_service
from therapy.services.exceptions import NotFoundError, ValidationError


class PatientServiceTests(TestCase):
    """Verify patient creation, validation, search, and updates."""

    def test_create_and_get_patient(self) -> None:
        patient = patient_service.create_patient(
            {
                "full_name": "Yusuf Adel",
                "date_of_birth": "2019-03-10",
                "gmfcs_level": "I",
                "guardian_name": "Mona Adel",
                "guardian_phone": "555-0199",
            }
        )
        fetched = patient_service.get_patient(patient.pk)
        self.assertEqual(fetched.full_name, "Yusuf Adel")
        self.assertEqual(fetched.gmfcs_level, "I")

    def test_create_patient_rejects_invalid_gmfcs(self) -> None:
        with self.assertRaises(ValidationError):
            patient_service.create_patient(
                {
                    "full_name": "Test Child",
                    "date_of_birth": "2020-01-01",
                    "gmfcs_level": "INVALID",
                    "guardian_name": "Parent",
                    "guardian_phone": "555-0100",
                }
            )

    def test_get_missing_patient_raises_not_found(self) -> None:
        with self.assertRaises(NotFoundError):
            patient_service.get_patient(9999)

    def test_update_and_filter_patients(self) -> None:
        p1 = patient_service.create_patient(
            {
                "full_name": "Zaid Tariq",
                "date_of_birth": "2017-07-07",
                "guardian_name": "Tariq",
                "guardian_phone": "555-0200",
            }
        )
        patient_service.update_patient(p1.pk, {"is_active": False})
        self.assertEqual(patient_service.list_patients(active_only=True).count(), 0)
        self.assertEqual(patient_service.list_patients(active_only=False, search="Zaid").count(), 1)
