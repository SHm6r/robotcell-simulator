from robotcell.controller import CellController



def test_preflight_sensors_are_healthy():
    cell = CellController()

    assert cell.sensors_ready() is True


def test_preflight_conveyors_are_healthy():
    cell = CellController()

    assert cell.conveyors_ready() is True


def test_cycle_does_not_start_when_sensor1_fails():
    cell = CellController()
    cell.sensor1.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_sensor2_fails():
    cell = CellController()
    cell.sensor2.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_sensor3_fails():
    cell = CellController()
    cell.sensor3.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_conveyor1_fails():
    cell = CellController()
    cell.conveyor1.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_conveyor2_fails():
    cell = CellController()
    cell.conveyor2.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_box_is_unsafe():
    cell = CellController()
    cell.precheck_box.foreign_object = True

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cycle_does_not_start_when_robot_is_not_ready():
    cell = CellController()
    cell.robot_arm.healthy = False

    result = cell.start()

    assert result is False
    assert cell.conveyor1.running is False
    assert cell.state == "FAULT"


def test_cell_starts_when_preflight_passes():
    cell = CellController()

    result = cell.start()

    assert result is True
    assert cell.state == "RUNNING"
    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False