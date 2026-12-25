from aiogram.fsm.state import State, StatesGroup


class AddProject(StatesGroup):
    name = State()
    category = State()
    description = State()
    apk = State()
    images = State()
    video = State()
    github = State()
    demo = State()
    version = State()
    status = State()
    note = State()
    confirm = State()


class SearchProject(StatesGroup):
    query = State()


class EditProject(StatesGroup):
    value = State()
    replace_images = State()
