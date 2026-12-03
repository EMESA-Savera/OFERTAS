"""Tests for the successful sign-in access audit."""

import importlib
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from flask.sessions import SecureCookieSessionInterface


PROJECT_ROOT = Path(__file__).resolve().parents[1]
API_DIR = PROJECT_ROOT / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))


def load_offer_app_module():
    sys.modules.pop("app_ofertas", None)
    with patch("os.makedirs"):
        return importlib.import_module("app_ofertas")


class AccessAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_offer_app_module()
        cls.module.app.session_interface = SecureCookieSessionInterface()

    def setUp(self):
        self.module.app.config["APP_NAME"] = "OFERTAS"

    def build_db_context(self, cursor):
        connection = MagicMock()
        connection.cursor.return_value = cursor
        context = MagicMock()
        context.__enter__.return_value = connection
        return context

    def test_password_login_records_one_parameterized_access(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = (41, 12, "Ana Prueba", 2, "Estandar", "hashed")
        context = self.build_db_context(cursor)
        user_data = {
            "id": 41,
            "num_operario": 12,
            "nombre": "Ana Prueba",
            "success": True,
        }

        with patch.object(self.module, "db_connection", return_value=context), patch.object(
            self.module, "verify_password", return_value=True
        ), patch.object(self.module, "build_authenticated_user_data", return_value=user_data):
            response = self.module.app.test_client().post(
                "/api/login", json={"usuario": "12", "password": "never-log-this"}
            )

        self.assertEqual(response.status_code, 200)
        insert_calls = [call for call in cursor.execute.call_args_list if "INSERT INTO ofertas.registro_accesos" in call.args[0]]
        self.assertEqual(len(insert_calls), 1)
        self.assertIn("VALUES (?, ?, ?, ?)", insert_calls[0].args[0])
        self.assertEqual(insert_calls[0].args[1], ("41", "Ana Prueba", "12", "OFERTAS"))
        self.assertNotIn("never-log-this", repr(insert_calls[0].args))

    def test_failed_password_login_does_not_record_access(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = (41, 12, "Ana Prueba", 2, "Estandar", "hashed")
        context = self.build_db_context(cursor)

        with patch.object(self.module, "db_connection", return_value=context), patch.object(
            self.module, "verify_password", return_value=False
        ):
            response = self.module.app.test_client().post(
                "/api/login", json={"usuario": "12", "password": "wrong"}
            )

        self.assertEqual(response.status_code, 401)
        self.assertFalse(any("INSERT INTO ofertas.registro_accesos" in call.args[0] for call in cursor.execute.call_args_list))

    def test_audit_write_error_does_not_block_password_login(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = (41, 12, "Ana Prueba", 2, "Estandar", "hashed")
        cursor.execute.side_effect = [None, RuntimeError("tabla no disponible")]
        context = self.build_db_context(cursor)
        user_data = {
            "id": 41,
            "num_operario": 12,
            "nombre": "Ana Prueba",
            "success": True,
        }

        with patch.object(self.module, "db_connection", return_value=context), patch.object(
            self.module, "verify_password", return_value=True
        ), patch.object(self.module, "build_authenticated_user_data", return_value=user_data):
            response = self.module.app.test_client().post(
                "/api/login", json={"usuario": "12", "password": "never-log-this"}
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(cursor.execute.call_count, 2)

    def test_missing_optional_user_fields_are_stored_as_null(self):
        cursor = MagicMock()

        with self.assertLogs(self.module.app.logger, level="WARNING"):
            self.module.record_successful_login_access(cursor, {"id": 41})

        self.assertEqual(cursor.execute.call_count, 1)
        self.assertEqual(cursor.execute.call_args.args[1], ("41", None, None, "OFERTAS"))

    def test_microsoft_app_callback_records_one_access(self):
        cursor = MagicMock()
        context = self.build_db_context(cursor)
        user_data = {
            "id": 41,
            "num_operario": 12,
            "nombre": "Ana Prueba",
            "success": True,
        }
        client = self.module.app.test_client()
        with client.session_transaction() as app_session:
            app_session["microsoft_auth_context"] = "app"
            app_session["microsoft_post_auth_redirect"] = "/"

        with patch.object(self.module, "db_connection", return_value=context), patch.object(
            self.module.OutlookGraphService, "complete_auth_flow", return_value={"profile": {}}
        ), patch.object(
            self.module, "resolve_general_user_from_microsoft_profile", return_value={"id_usuario": 41}
        ), patch.object(self.module, "build_authenticated_user_data", return_value=user_data):
            response = client.get("/auth/outlook/callback?code=mock-code")

        self.assertEqual(response.status_code, 302)
        insert_calls = [call for call in cursor.execute.call_args_list if "INSERT INTO ofertas.registro_accesos" in call.args[0]]
        self.assertEqual(len(insert_calls), 1)
        self.assertEqual(insert_calls[0].args[1], ("41", "Ana Prueba", "12", "OFERTAS"))


if __name__ == "__main__":
    unittest.main()
