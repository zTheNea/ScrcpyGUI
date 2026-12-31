"""Tests for UI/UX design tokens, preset categories, and error diagnostics."""
import unittest
from presets import PRESETS, PRESET_CATEGORIES, COLORS
from ui.theme import C
from ui.services import diagnose_exit


class TestUIUXImprovements(unittest.TestCase):
    def test_preset_categories_completeness(self):
        """Every preset key in PRESETS should belong to a category."""
        all_cat_keys = set()
        for cat_info in PRESET_CATEGORIES.values():
            self.assertIn("title", cat_info)
            self.assertIn("keys", cat_info)
            for k in cat_info["keys"]:
                all_cat_keys.add(k)
                self.assertIn(k, PRESETS, f"Category key {k} must exist in PRESETS")

        for preset_key in PRESETS:
            self.assertIn(
                preset_key,
                all_cat_keys,
                f"Preset '{preset_key}' is not classified in any PRESET_CATEGORIES",
            )

    def test_wcag_color_tokens(self):
        """Ensure all required color tokens exist and are valid hex strings in both palettes."""
        required_legacy = ["bg", "card", "card_hover", "border", "accent", "text", "text2", "muted", "danger"]
        for r in required_legacy:
            self.assertIn(r, COLORS)
            self.assertTrue(COLORS[r].startswith("#"), f"{r} must be a hex color")

        required_studio = ["bg", "surface", "elevated", "hover", "border", "cyan", "indigo", "text", "text2", "muted", "danger", "success"]
        for r in required_studio:
            self.assertIn(r, C)
            self.assertTrue(C[r].startswith("#"), f"Studio token {r} must be a hex color")

    def test_diagnose_exit_reason_and_no_wifi_ip_false_positive(self):
        """Verify human-friendly UX error diagnosis without false positives on mere IP mentions."""
        # 1. Stay awake error
        d1 = diagnose_exit(["scrcpy 5.0", "ERROR: Cannot request to stay awake if control is disabled"])
        self.assertIsNotNone(d1)
        self.assertIn("despierto", d1.message.lower())

        # 2. Show touches error
        d2 = diagnose_exit(["ERROR: Cannot request to show touches if control is disabled"])
        self.assertIsNotNone(d2)
        self.assertIn("toques", d2.message.lower())

        # 3. Server missing error
        d3 = diagnose_exit(["ERROR: 'scrcpy-server' does not exist"])
        self.assertIsNotNone(d3)
        self.assertIn("scrcpy-server", d3.message.lower())

        # 4. Unauthorized
        d4 = diagnose_exit(["adb: device unauthorized. Please check the confirmation dialog."])
        self.assertIsNotNone(d4)
        self.assertIn("autorizado", d4.message.lower())

        # 5. Unrelated log mentioning a private IP should NOT trigger generic Wi-Fi crash diagnosis
        d5 = diagnose_exit(["INFO: Connected to 192.168.1.50:5555", "scrcpy finished normally"])
        self.assertIsNone(d5)

        # 6. Genuine network failure over TCP/IP SHOULD trigger Wi-Fi diagnosis
        d6 = diagnose_exit(["adb: error: protocol fault (couldn't read status) on 192.168.1.50:5555"])
        self.assertIsNotNone(d6)
        self.assertIn("wi-fi", d6.message.lower())


if __name__ == "__main__":
    unittest.main()
