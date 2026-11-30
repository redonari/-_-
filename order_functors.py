from dataclasses import dataclass
#fc400e72c33d5eaac3905881118b069fe2d3243d4931a3b687f10043b66451c8

@dataclass(frozen=True)
class OptionalBox:
    value: object

    def map(self, function):
        if self.value is None:
            return OptionalBox(None)
        return OptionalBox(function(self.value))


def lazy(function):
    def with_args(*args):
        def run():
            return function(*args)
        return run
    return with_args


def order_totals(orders):
    return list(map(lambda order: order["total"], orders))


def find_order(orders, order_id):
    return OptionalBox(next(
        filter(lambda order: order["id"] == order_id, orders),
        None,
    ))


def prepare_search(orders):
    def with_id(order_id):
        def with_field(field):
            def run():
                return find_order(orders, order_id).map(
                    lambda order: order[field]
                ).value
            return run
        return with_field
    return with_id


def functor_laws(box):
    return {
        "identity": box.map(lambda x: x) == box,
        "composition": (
            box.map(lambda x: (x + 1) * 2)
            == box.map(lambda x: x + 1).map(lambda x: x * 2)
        ),
    }


if __name__ == "__main__":
    # 
    totals_task = lazy(order_totals)
    map_task = lazy(OptionalBox.map)
    laws_task = lazy(functor_laws)

    orders = [
        {"id": 1, "total": 100, "status": "paid"},
        {"id": 2, "total": 250, "status": "new"},
        {"id": 3, "total": 75, "status": "paid"},
    ]

    # 
    totals_run = totals_task(orders)
    search = prepare_search(orders)

    search_by_id = search(2)
    total_run = search_by_id("total")
    status_run = search_by_id("status")
    missing_by_id = search(99)
    missing_run = missing_by_id("total")

    doubled_run = map_task(OptionalBox(5), lambda x: x * 2)
    empty_run = map_task(OptionalBox(None), lambda x: x * 2)
    laws_run = laws_task(OptionalBox(5))
    empty_laws_run = laws_task(OptionalBox(None))

    # 
    print("Суммы заказов:", totals_run())
    print("Удвоение:", doubled_run().value)
    print("Пустая коробка:", empty_run().value)
    print("Сумма заказа 2:", total_run())
    print("Статус заказа 2:", status_run())
    print("Несуществующий заказ:", missing_run())
    print("Законы для 5:", laws_run())
    print("Законы для None:", empty_laws_run())
