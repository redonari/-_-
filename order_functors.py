from dataclasses import dataclass
from functools import reduce


@dataclass(frozen=True)
class OptionalBox:
    value: object

    def map(self, func):
        return OptionalBox(None if self.value is None else func(self.value))


if __name__ == "__main__":
    print((lambda orders, compose, cmap, get, option, omap, find_by_id: tuple(map(
        lambda thunk: thunk(),
        (
            lambda: list(cmap(get("total"))(orders)),
            lambda: (
                omap(lambda x: x * 2)(option(5)),
                omap(lambda x: x * 2)(option(None)),
            ),
            lambda: (
                omap(get("total"))(find_by_id(orders)(2)).value,
                omap(get("total"))(find_by_id(orders)(99)).value,
            ),
            lambda: tuple(map(
                lambda box: (
                    omap(lambda x: x)(box) == box,
                    omap(compose(lambda x: x + 1, lambda x: x * 2))(box)
                    == omap(lambda x: x * 2)(omap(lambda x: x + 1)(box)),
                ),
                (option(5), option(None)),
            )),
        ),
    )))(
        [
            {"id": 1, "total": 100, "status": "paid"},
            {"id": 2, "total": 250, "status": "new"},
            {"id": 3, "total": 75, "status": "paid"},
        ],
        lambda *fs: reduce(lambda f, g: lambda x: g(f(x)), fs),
        lambda f: lambda items: map(f, items),
        lambda key: lambda item: item[key],
        OptionalBox,
        lambda f: lambda box: box.map(f),
        lambda items: lambda order_id: OptionalBox(
            next(filter(lambda order: order["id"] == order_id, items), None)
        ),
    ))
