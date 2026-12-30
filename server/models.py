"""Validated, bounded planning API contract."""

from datetime import date
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator

Money = Annotated[int, Field(strict=True, ge=0, le=1_000_000)]
Price = Annotated[int, Field(strict=True, ge=1, le=1_000_000)]
Quantity = Annotated[int, Field(strict=True, ge=0, le=60)]
Label = Annotated[str, Field(min_length=1, max_length=80)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Pack(StrictModel):
    quantity: Annotated[int, Field(strict=True, ge=1, le=60)]
    price_cents: Price
    period_prices_cents: list[Price | None] | None = Field(default=None, min_length=1, max_length=14)


class Item(StrictModel):
    name: Label
    unit: Label
    initial_stock: Quantity
    capacity: Annotated[int, Field(strict=True, ge=1, le=60)]
    minimum_final_stock: Quantity = 0
    demand: list[Quantity] = Field(min_length=1, max_length=14)
    packs: list[Pack] = Field(min_length=1, max_length=3)

    @model_validator(mode="after")
    def check_capacity(self):
        if (
            self.initial_stock > self.capacity
            or self.minimum_final_stock > self.capacity
            or any(d > self.capacity for d in self.demand)
        ):
            raise ValueError("stock/demande supérieur à la capacité")
        if any(p.quantity > self.capacity for p in self.packs):
            raise ValueError("conditionnement supérieur à la capacité")
        return self


class Scenario(StrictModel):
    name: Label
    initial_cash_cents: Money
    credits_cents: list[Money] = Field(min_length=1, max_length=14)
    period_dates: list[str] | None = Field(default=None, min_length=1, max_length=14)
    items: list[Item] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def check_periods(self):
        if any(len(i.demand) != len(self.credits_cents) for i in self.items):
            raise ValueError("une demande par période est nécessaire")
        for item in self.items:
            for pack in item.packs:
                if pack.period_prices_cents is not None and len(pack.period_prices_cents) != len(self.credits_cents):
                    raise ValueError("un prix ou une indisponibilité par période est nécessaire")

        if self.period_dates is not None:
            if len(self.period_dates) != len(self.credits_cents):
                raise ValueError("une date par période est nécessaire")

            dates = [date.fromisoformat(value) for value in self.period_dates]

            if any(d.isoformat() != value for d, value in zip(dates, self.period_dates)):
                raise ValueError("format de date attendu : AAAA-MM-JJ")

            if any(a >= b for a, b in zip(dates, dates[1:])):
                raise ValueError("les dates doivent être strictement croissantes")

        if len({i.name.casefold() for i in self.items}) != len(self.items):
            raise ValueError("les noms de produits doivent être uniques")
        return self
