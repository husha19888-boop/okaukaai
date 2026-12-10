from aiogram.fsm.state import State, StatesGroup


class Order(StatesGroup):
    style = State()
    material = State()
    receipt = State()


class Deliver(StatesGroup):
    result = State()


class Trial(StatesGroup):
    text = State()


class Obuna(StatesGroup):
    receipt = State()


class Enhance(StatesGroup):
    waiting = State()
