"""Smart Delivery Management System - BCS103 OOP (Assignment 02)"""


# ---------- Validation helpers ----------

def _text(name):
    def check(v):
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{name} cannot be empty.")
        return v.strip()
    return check


def _num(name, positive=True):
    def check(v):
        try:
            v = float(v)
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be a number.")
        if v < 0 or (positive and v == 0):
            raise ValueError(f"{name} must be greater than 0." if positive
                             else f"{name} cannot be negative.")
        return v
    return check


class Field:
    """Validated property stored in a protected attribute."""

    def __init__(self, check):
        self.check = check

    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, owner=None):
        return self if obj is None else getattr(obj, self.name)

    def __set__(self, obj, value):
        setattr(obj, self.name, self.check(value))


# ---------- Shipment classes ----------

class Shipment:
    TrackingCode = Field(_text("Tracking Code"))
    Description = Field(_text("Description"))
    Weight = Field(_num("Weight"))
    DeliveryFee = Field(_num("Delivery Fee"))
    Destination = Field(_text("Destination"))

    def __init__(self, tracking_code, description, weight,
                 delivery_fee, destination):
        self.TrackingCode = tracking_code
        self.Description = description
        self.Weight = weight
        self.DeliveryFee = delivery_fee
        self.Destination = destination

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + self.Weight * 5

    def UpdateDeliveryFee(self, new_fee):
        self.DeliveryFee = new_fee

    def _details(self):
        return [("Tracking Code", self.TrackingCode),
                ("Description", self.Description),
                ("Weight", f"{self.Weight:g} KG"),
                ("Delivery Fee", f"{self.DeliveryFee:g} EGP")]

    def PrintShipment(self):
        print("\n" + type(self).__name__.replace("Shipment", " Shipment") + "\n")
        for label, value in self._details() + [
                ("Estimated Cost", f"{self.EstimatedCost:g} EGP")]:
            print(f"{label:<20}: {value}")


class StandardShipment(Shipment):
    pass


class ExpressShipment(Shipment):
    ExtraFee = Field(_num("Extra Fee", positive=False))

    def __init__(self, *args, extra_fee):
        super().__init__(*args)
        self.ExtraFee = extra_fee

    @property
    def EstimatedCost(self):
        return super().EstimatedCost + self.ExtraFee

    def _details(self):
        return super()._details() + [("Extra Fee", f"{self.ExtraFee:g} EGP")]


class InternationalShipment(Shipment):
    DestinationCountry = Field(_text("Destination Country"))
    CustomsFee = Field(_num("Customs Fee", positive=False))

    def __init__(self, tracking_code, description, weight, delivery_fee,
                 *, destination_country, customs_fee):
        super().__init__(tracking_code, description, weight,
                         delivery_fee, destination_country)
        self.DestinationCountry = destination_country
        self.CustomsFee = customs_fee

    @property
    def EstimatedCost(self):
        return super().EstimatedCost + self.CustomsFee

    def _details(self):
        return super()._details() + [
            ("Destination Country", self.DestinationCountry),
            ("Customs Fee", f"{self.CustomsFee:g} EGP")]


# ---------- DeliveryCenter ----------

class DeliveryCenter:
    MAX_SHIPMENTS = 20
    CenterName = Field(_text("Center Name"))

    def __init__(self, center_name):
        self.CenterName = center_name
        self.__shipments = []

    @property
    def Shipments(self):
        return tuple(self.__shipments)

    def __getitem__(self, index):
        return self.__shipments[index]

    def __setitem__(self, index, shipment):
        if not isinstance(shipment, Shipment):
            raise TypeError("Invalid Shipment Object.")
        self.__shipments[index] = shipment

    def AddShipment(self, shipment):
        if not isinstance(shipment, Shipment):
            print("Invalid Shipment.")
        elif len(self.__shipments) >= self.MAX_SHIPMENTS:
            print("Delivery Center is Full.")
        else:
            self.__shipments.append(shipment)
            print("Shipment Added Successfully.")
            return True
        return False

    def RemoveShipment(self, tracking_code):
        for s in self.__shipments:
            if s.TrackingCode == tracking_code:
                self.__shipments.remove(s)
                return True
        return False

    def PrintAllShipments(self):
        print("\n" + "=" * 42 + f"\nDelivery Center : {self.CenterName}\n" + "=" * 42)
        if not self.__shipments:
            print("No Shipments Available.")
        for s in self.__shipments:
            s.PrintShipment()
            print("\n" + "-" * 42)


# ---------- Input helpers ----------

TEXT, POSITIVE, NON_NEGATIVE = (_text("This field"), _num("Value"),
                                _num("Value", positive=False))


def ask(prompt, check=TEXT):
    while True:
        try:
            return check(input(prompt + ": "))
        except ValueError as e:
            print(e)


def read_common():
    return (ask("Enter Tracking Code"), ask("Enter Description"),
            ask("Enter Weight (KG)", POSITIVE),
            ask("Enter Delivery Fee (EGP)", POSITIVE))


def choose(options):
    print("\nChoose Shipment Type:")
    for i, name in enumerate(options, 1):
        print(f"{i}. {name}")
    while True:
        c = input("Enter your choice: ").strip()
        if c.isdigit() and 1 <= int(c) <= len(options):
            return options.pop(int(c) - 1)
        print("Invalid choice.")


# ---------- Main ----------

def Main():
    center = DeliveryCenter(ask("Enter Delivery Center Name"))
    types = ["Standard", "Express", "International"]

    while types:
        kind = choose(types)
        print(f"\nEnter {kind} Shipment Data")
        data = read_common()

        if kind == "Standard":
            shipment = StandardShipment(*data, ask("Enter Destination"))
        elif kind == "Express":
            shipment = ExpressShipment(
                *data, ask("Enter Destination"), extra_fee=ask("Enter Extra Fee (EGP)", NON_NEGATIVE))
        else:
            shipment = InternationalShipment(
                *data,
                destination_country=ask("Enter Destination Country"),
                customs_fee=ask("Enter Customs Fee (EGP)", NON_NEGATIVE))

        center.AddShipment(shipment)

    center.PrintAllShipments()

    code = ask("\nEnter Tracking Code to Search")
    found = next((s for s in center.Shipments if s.TrackingCode == code), None)
    if found:
        print("Shipment Found Successfully.")
        found.PrintShipment()
    else:
        print("Shipment Not Found.")

    code = ask("\nEnter Tracking Code to Remove")
    print("Shipment Removed Successfully." if center.RemoveShipment(code)
          else "Shipment Not Found.")

    print("\nRemaining Shipments:")
    center.PrintAllShipments()


if __name__ == "__main__":
    Main()
