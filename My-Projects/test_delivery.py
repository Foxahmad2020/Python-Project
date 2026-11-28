import contextlib
import io
import unittest
from unittest.mock import patch

from Assignment import DeliveryAddress, DeliveryCenter, Shipment, main


def make_shipment(code="SH-101", description="Laptop", weight=3.0, fee=100.0):
    return Shipment(code, description, weight, fee, DeliveryAddress("Cairo", "Tahrir Street", 15))


def run_console(values):
    iterator = iter(values)

    def fake_input(prompt=""):
        value = next(iterator)
        print(prompt + value)
        return value

    buffer = io.StringIO()
    with patch("builtins.input", fake_input), contextlib.redirect_stdout(buffer):
        main()
    return buffer.getvalue()


SHIPMENT_1_INPUT = ["SH-101", "Laptop", "3", "100", "Cairo", "Tahrir Street", "15"]
SHIPMENT_2_INPUT = ["SH-102", "Phone", "1.5", "50", "Giza", "Haram Street", "7"]
SHIPMENT_3_INPUT = ["SH-103", "TV", "10", "200", "Alexandria", "Corniche Street", "3"]

EXPECTED_PDF_OUTPUT = (
    "Enter Shipment 1 Data\n"
    "Tracking Code: SH-101\n"
    "Description: Laptop\n"
    "Weight: 3\n"
    "Delivery Fee: 100\n"
    "City: Cairo\n"
    "Street: Tahrir Street\n"
    "Building Number: 15\n"
    "\n"
    "Shipment added successfully.\n"
    "\n"
    "--- All Shipments\n"
    "---Tracking Code:\n"
    "SH-101 Description:\n"
    "Laptop Weight: 3 KG\n"
    "Delivery Fee: 100 EGP\n"
    "Destination: 15 Tahrir Street, Cairo\n"
    "Estimated Cost: 115 EGP\n"
    "\n"
    "Enter a tracking code to search: SH-101\n"
    "Shipment found: SH-101 - Laptop\n"
)

EXPECTED_THREE_SHIPMENTS_OUTPUT = (
    "Enter Shipment 1 Data\n"
    "Tracking Code: SH-101\n"
    "Description: Laptop\n"
    "Weight: 3\n"
    "Delivery Fee: 100\n"
    "City: Cairo\n"
    "Street: Tahrir Street\n"
    "Building Number: 15\n"
    "\n"
    "Shipment added successfully.\n"
    "\n"
    "Enter Shipment 2 Data\n"
    "Tracking Code: SH-102\n"
    "Description: Phone\n"
    "Weight: 1.5\n"
    "Delivery Fee: 50\n"
    "City: Giza\n"
    "Street: Haram Street\n"
    "Building Number: 7\n"
    "\n"
    "Shipment added successfully.\n"
    "\n"
    "Enter Shipment 3 Data\n"
    "Tracking Code: SH-103\n"
    "Description: TV\n"
    "Weight: 10\n"
    "Delivery Fee: 200\n"
    "City: Alexandria\n"
    "Street: Corniche Street\n"
    "Building Number: 3\n"
    "\n"
    "Shipment added successfully.\n"
    "\n"
    "--- All Shipments\n"
    "---Tracking Code:\n"
    "SH-101 Description:\n"
    "Laptop Weight: 3 KG\n"
    "Delivery Fee: 100 EGP\n"
    "Destination: 15 Tahrir Street, Cairo\n"
    "Estimated Cost: 115 EGP\n"
    "\n"
    "---Tracking Code:\n"
    "SH-102 Description:\n"
    "Phone Weight: 1.5 KG\n"
    "Delivery Fee: 50 EGP\n"
    "Destination: 7 Haram Street, Giza\n"
    "Estimated Cost: 57.5 EGP\n"
    "\n"
    "---Tracking Code:\n"
    "SH-103 Description:\n"
    "TV Weight: 10 KG\n"
    "Delivery Fee: 200 EGP\n"
    "Destination: 3 Corniche Street, Alexandria\n"
    "Estimated Cost: 250 EGP\n"
    "\n"
    "Enter a tracking code to search: SH-103\n"
    "Shipment found: SH-103 - TV\n"
)

EXPECTED_SHIPMENT_1_PRINT = (
    "---Tracking Code:\n"
    "SH-101 Description:\n"
    "Laptop Weight: 3 KG\n"
    "Delivery Fee: 100 EGP\n"
    "Destination: 15 Tahrir Street, Cairo\n"
    "Estimated Cost: 115 EGP\n"
    "\n"
)


class ExpectedOutputTests(unittest.TestCase):
    def test_output_matches_pdf_image_exactly(self):
        self.assertEqual(run_console(SHIPMENT_1_INPUT + ["SH-101"]), EXPECTED_PDF_OUTPUT)

    def test_shipment_not_found(self):
        expected = EXPECTED_PDF_OUTPUT.replace(
            "Enter a tracking code to search: SH-101\nShipment found: SH-101 - Laptop\n",
            "Enter a tracking code to search: XXX\nShipment not found\n",
        )
        self.assertEqual(run_console(SHIPMENT_1_INPUT + ["XXX"]), expected)

    def test_three_shipments_when_count_is_three(self):
        values = SHIPMENT_1_INPUT + SHIPMENT_2_INPUT + SHIPMENT_3_INPUT + ["SH-103"]
        with patch("Assignment.SHIPMENTS_COUNT", 3):
            self.assertEqual(run_console(values), EXPECTED_THREE_SHIPMENTS_OUTPUT)

    def test_invalid_input_asks_again(self):
        values = ["SH-101", "Laptop", "abc", "-3", "3", "100", "Cairo", "Tahrir Street", "0", "15", "SH-101"]
        output = run_console(values)
        self.assertEqual(output.count("Invalid input, try again."), 3)
        self.assertIn("Laptop Weight: 3 KG", output)
        self.assertIn("Destination: 15 Tahrir Street, Cairo", output)


class DeliveryAddressTests(unittest.TestCase):
    def test_full_address(self):
        self.assertEqual(DeliveryAddress("Cairo", "Tahrir Street", 15).get_full_address(), "15 Tahrir Street, Cairo")

    def test_fields(self):
        a = DeliveryAddress("Cairo", "Nile", 5)
        self.assertEqual((a.city, a.street, a.building_number), ("Cairo", "Nile", 5))


class ShipmentTests(unittest.TestCase):
    def test_properties(self):
        s = make_shipment()
        self.assertEqual(s.tracking_code, "SH-101")
        self.assertEqual(s.description, "Laptop")
        self.assertEqual(s.weight, 3.0)
        self.assertEqual(s.delivery_fee, 100.0)
        self.assertEqual(s.destination.city, "Cairo")

    def test_estimated_cost(self):
        self.assertEqual(make_shipment().estimated_cost, 115.0)

    def test_tracking_code_read_only(self):
        with self.assertRaises(AttributeError):
            make_shipment().tracking_code = "X"

    def test_delivery_fee_read_only_from_outside(self):
        with self.assertRaises(AttributeError):
            make_shipment().delivery_fee = 1

    def test_description_validation(self):
        s = make_shipment()
        with self.assertRaises(ValueError):
            s.description = "   "
        s.description = "Book"
        self.assertEqual(s.description, "Book")

    def test_weight_validation(self):
        s = make_shipment()
        with self.assertRaises(ValueError):
            s.weight = 0
        with self.assertRaises(ValueError):
            s.weight = -3
        s.weight = 4
        self.assertEqual(s.weight, 4)

    def test_constructor_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            make_shipment(code="")
        with self.assertRaises(ValueError):
            make_shipment(description="")
        with self.assertRaises(ValueError):
            make_shipment(weight=0)

    def test_update_delivery_fee_valid(self):
        s = make_shipment()
        s.update_delivery_fee(50)
        self.assertEqual(s.delivery_fee, 50)
        self.assertEqual(s.estimated_cost, 65)

    def test_update_delivery_fee_invalid(self):
        s = make_shipment()
        s.update_delivery_fee(0)
        s.update_delivery_fee(-10)
        self.assertEqual(s.delivery_fee, 100.0)

    def test_destination_read_write(self):
        s = make_shipment()
        s.destination = DeliveryAddress("Giza", "Pyramids", 7)
        self.assertEqual(s.destination.get_full_address(), "7 Pyramids, Giza")

    def test_print_shipment(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            make_shipment().print_shipment()
        self.assertEqual(buffer.getvalue() + "\n", EXPECTED_SHIPMENT_1_PRINT)


class DeliveryCenterTests(unittest.TestCase):
    def test_add_and_get(self):
        c = DeliveryCenter()
        s = make_shipment()
        self.assertTrue(c.add_shipment(s))
        self.assertIs(c[0], s)

    def test_add_uses_first_available_position(self):
        c = DeliveryCenter()
        a, b, d = make_shipment("A"), make_shipment("B"), make_shipment("D")
        c.add_shipment(a)
        c.add_shipment(b)
        c[0] = None
        c.add_shipment(d)
        self.assertIs(c[0], d)
        self.assertIs(c[1], b)

    def test_full_center_returns_false(self):
        c = DeliveryCenter()
        for i in range(10):
            self.assertTrue(c.add_shipment(make_shipment(f"C{i}")))
        self.assertFalse(c.add_shipment(make_shipment("EXTRA")))

    def test_get_invalid_index_returns_none(self):
        c = DeliveryCenter()
        c.add_shipment(make_shipment())
        self.assertIsNone(c[-1])
        self.assertIsNone(c[10])
        self.assertIsNone(c[100])

    def test_empty_slot_returns_none(self):
        self.assertIsNone(DeliveryCenter()[5])

    def test_set_replaces_shipment(self):
        c = DeliveryCenter()
        c.add_shipment(make_shipment("A"))
        new = make_shipment("B")
        c[0] = new
        self.assertIs(c[0], new)

    def test_set_invalid_index_does_nothing(self):
        c = DeliveryCenter()
        c[-1] = make_shipment()
        c[10] = make_shipment()
        for i in range(10):
            self.assertIsNone(c[i])


if __name__ == "__main__":
    unittest.main()
