"""End-to-end API integration tests for controllers."""

from datetime import datetime, timedelta, timezone as dt_timezone
import json

from django.test import TestCase


class ControllerIntegrationTests(TestCase):
    """Exercise the full HTTP -> Middleware -> Controller -> Service -> Model flow."""

    def _post_json(self, url: str, payload: dict):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_full_therapy_and_billing_workflow(self) -> None:
        # 1. Create patient
        p_resp = self._post_json(
            "/api/patients/",
            {
                "full_name": "Kareem Sami",
                "date_of_birth": "2018-09-20",
                "gmfcs_level": "II",
                "guardian_name": "Huda Sami",
                "guardian_phone": "555-0303",
            },
        )
        self.assertEqual(p_resp.status_code, 201)
        patient_id = p_resp.json()["data"]["id"]

        # 2. Create therapist
        t_resp = self._post_json(
            "/api/therapists/",
            {
                "full_name": "Dr. Lina Faris",
                "specialty": "physical",
                "license_number": "PT-9001",
                "hourly_rate": "120.00",
            },
        )
        self.assertEqual(t_resp.status_code, 201)
        therapist_id = t_resp.json()["data"]["id"]

        # 3. Schedule session
        start = (datetime.now(dt_timezone.utc) + timedelta(days=1)).isoformat()
        s_resp = self._post_json(
            "/api/sessions/",
            {
                "patient_id": patient_id,
                "therapist_id": therapist_id,
                "scheduled_at": start,
                "duration_minutes": 60,
            },
        )
        self.assertEqual(s_resp.status_code, 201)
        session_id = s_resp.json()["data"]["id"]

        # 4. Complete session
        c_resp = self._post_json(
            f"/api/sessions/{session_id}/complete/",
            {"clinical_notes": "Completed balance exercises."},
        )
        self.assertEqual(c_resp.status_code, 200)
        self.assertEqual(c_resp.json()["data"]["status"], "completed")

        # 5. Generate invoice
        inv_resp = self._post_json(
            "/api/invoices/",
            {"patient_id": patient_id, "session_ids": [session_id]},
        )
        self.assertEqual(inv_resp.status_code, 201)
        invoice_data = inv_resp.json()["data"]
        self.assertEqual(invoice_data["total_amount"], "120.00")

        # 6. Record payment
        pay_resp = self._post_json(
            f"/api/invoices/{invoice_data['id']}/payments/",
            {"amount": "120.00", "method": "card", "reference_number": "TXN-123"},
        )
        self.assertEqual(pay_resp.status_code, 201)

        # 7. Verify invoice is paid
        get_inv = self.client.get(f"/api/invoices/{invoice_data['id']}/")
        self.assertEqual(get_inv.status_code, 200)
        self.assertEqual(get_inv.json()["data"]["status"], "paid")
        self.assertEqual(get_inv.json()["data"]["balance_due"], "0.00")

    def test_not_found_returns_structured_404(self) -> None:
        resp = self.client.get("/api/patients/99999/")
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.json()["error"], "not_found")
