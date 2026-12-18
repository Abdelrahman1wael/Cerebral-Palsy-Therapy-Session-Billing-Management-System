"""Unit tests for session_service scheduling and lifecycle."""

from datetime import datetime, timedelta, timezone as dt_timezone
from decimal import Decimal

from django.test import TestCase

from config.constants import SessionStatus
from therapy.services import session_service
from therapy.services.exceptions import ConflictError
from therapy.tests.factories import make_patient, make_therapist


class SessionServiceTests(TestCase):
    """Verify session scheduling, proration, overlap detection, and transitions."""

    def test_schedule_session_prorates_fee(self) -> None:
        patient = make_patient()
        therapist = make_therapist(hourly_rate=Decimal("100.00"))
        start = datetime.now(dt_timezone.utc) + timedelta(days=2)

        session = session_service.schedule_session(
            {
                "patient_id": patient.pk,
                "therapist_id": therapist.pk,
                "scheduled_at": start.isoformat(),
                "duration_minutes": 45,
            }
        )
        self.assertEqual(session.session_fee, Decimal("75.00"))
        self.assertEqual(session.status, SessionStatus.SCHEDULED)

    def test_overlapping_session_raises_conflict(self) -> None:
        patient = make_patient()
        therapist = make_therapist()
        start = datetime.now(dt_timezone.utc) + timedelta(days=3)

        session_service.schedule_session(
            {
                "patient_id": patient.pk,
                "therapist_id": therapist.pk,
                "scheduled_at": start.isoformat(),
                "duration_minutes": 60,
            }
        )

        with self.assertRaises(ConflictError):
            session_service.schedule_session(
                {
                    "patient_id": patient.pk,
                    "therapist_id": therapist.pk,
                    "scheduled_at": (start + timedelta(minutes=30)).isoformat(),
                    "duration_minutes": 60,
                }
            )

    def test_complete_and_prevent_double_transition(self) -> None:
        patient = make_patient()
        therapist = make_therapist()
        start = datetime.now(dt_timezone.utc) + timedelta(days=1)

        session = session_service.schedule_session(
            {
                "patient_id": patient.pk,
                "therapist_id": therapist.pk,
                "scheduled_at": start.isoformat(),
            }
        )
        completed = session_service.complete_session(session.pk, "Good gait progress.")
        self.assertEqual(completed.status, SessionStatus.COMPLETED)

        with self.assertRaises(ConflictError):
            session_service.cancel_session(session.pk, "Too late")
