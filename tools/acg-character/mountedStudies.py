"""Visual controls for independent mounted studies with compact hold records."""
from importlib import import_module

controls={"257":"242","258":"242","261":"258","262":"258","271":"262","283":"271","288":"283","293":"288"}
folders=frozenset("rain82cloth"+v for v in controls)


def rooms(version):
    ref=controls[version]
    return import_module("cloth"+version).room,import_module("cloth"+ref).room
