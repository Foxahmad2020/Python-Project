# Classes

class DeliveryAddress:
    def __init__(self, city, street, building_number):
        self.city = city
        self.street = street
        self.building_number = building_number

    def get_full_address(self):
        return f"{self.building_number} {self.street}, {self.city}"


class Shipment:
    def __init__(self, tracking_code, description, weight, delivery_fee, destination):
        if not str(tracking_code).strip():
            raise ValueError("Tracking code is required.")
        self.__tracking_code = tracking_code
        self.description = description
        self.weight = weight
        self.__delivery_fee = delivery_fee if delivery_fee > 0 else 0
        self.destination = destination

    @property
    def tracking_code(self):
        return self.__tracking_code

    @property
    def description(self):
        return self.__description

    @description.setter
    def description(self, value):
        if not str(value).strip():
            raise ValueError("Description cannot be empty.")
        self.__description = value

    @property
    def weight(self):
        return self.__weight

    @weight.setter
    def weight(self, value):
        if value <= 0:
            raise ValueError("Weight must be greater than 0.")
        self.__weight = value

    @property
    def delivery_fee(self):
        return self.__delivery_fee

    @property
    def estimated_cost(self):
        return self.__delivery_fee + self.__weight * 5

    def update_delivery_fee(self, new_fee):
        if new_fee > 0:
            self.__delivery_fee = new_fee

    def print_shipment(self):
        print("---Tracking Code:")
        print(f"{self.tracking_code} Description:")
        print(f"{self.description} Weight: {self.weight:g} KG")
        print(f"Delivery Fee: {self.delivery_fee:g} EGP")
        print(f"Destination: {self.destination.get_full_address()}")
        print(f"Estimated Cost: {self.estimated_cost:g} EGP")


class DeliveryCenter:
    CAPACITY = 10

    def __init__(self):
        self.__shipments = [None] * self.CAPACITY

    def __getitem__(self, index):
        if not isinstance(index, int) or index < 0 or index >= self.CAPACITY:
            return None
        return self.__shipments[index]

    def __setitem__(self, index, shipment):
        if not isinstance(index, int) or index < 0 or index >= self.CAPACITY:
            return
        self.__shipments[index] = shipment

    def add_shipment(self, shipment):
        for i in range(self.CAPACITY):
            if self.__shipments[i] is None:
                self.__shipments[i] = shipment
                return True
        return False


# main
SHIPMENTS_COUNT = 1


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Invalid input, try again.")


def read_number(prompt, cast):
    while True:
        try:
            value = cast(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Invalid input, try again.")


def main():
    center = DeliveryCenter()

    for i in range(1, SHIPMENTS_COUNT + 1):
        print(f"Enter Shipment {i} Data")
        code = read_text("Tracking Code: ")
        description = read_text("Description: ")
        weight = read_number("Weight: ", float)
        fee = read_number("Delivery Fee: ", float)
        city = read_text("City: ")
        street = read_text("Street: ")
        building = read_number("Building Number: ", int)

        shipment = Shipment(code, description, weight, fee, DeliveryAddress(city, street, building))

        print()
        if center.add_shipment(shipment):
            print("Shipment added successfully.")
        else:
            print("Delivery center is full.")
        print()

    print("--- All Shipments")
    for i in range(SHIPMENTS_COUNT):
        item = center[i]
        if item is not None:
            item.print_shipment()
            print()

    search_code = input("Enter a tracking code to search: ").strip()

    found = None
    for i in range(DeliveryCenter.CAPACITY):
        current = center[i]
        if current is not None and current.tracking_code == search_code:
            found = current
            break

    if found is not None:
        print(f"Shipment found: {found.tracking_code} - {found.description}")
    else:
        print("Shipment not found")


if __name__ == "__main__":
    main()
