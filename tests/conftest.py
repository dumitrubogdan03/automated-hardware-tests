import pytest

from host.pico import Pico


def pytest_addoption(parser):
    parser.addoption("--pico-port", default="/dev/ttyACM0", help="USB serial port of the Pico")


@pytest.fixture(scope="session")
def pico(request):
    board = Pico(request.config.getoption("--pico-port"))
    yield board
    board.pwm_off()
    board.close()


@pytest.fixture(scope="session")
def scope():
    import dwfpy as dwf
    from host.scope import Scope

    with dwf.Device() as device:
        yield Scope(device)
