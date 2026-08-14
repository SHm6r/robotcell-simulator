from robotcell.controller import CellController

### 허용 전이

def test_transition_idle_start():
    cell = CellController()

    cell.transition("start")

    assert cell.state == "RUNNING"


def test_transition_idle_shutdown():
    cell = CellController()

    cell.transition("shutdown")

    assert cell.state == "SHUTDOWN"


def test_transition_shutdown_idle():
    cell = CellController()

    cell.transition("shutdown")
    cell.transition("start")

    assert cell.state == "IDLE"


def test_transition_running_pause():
    cell = CellController()

    cell.transition("start")
    cell.transition("pause")

    assert cell.state == "PAUSED"


def test_transition_paused_resume():
    cell = CellController()

    cell.transition("start")
    cell.transition("pause")
    cell.transition("resume")

    assert cell.state == "RUNNING"


def test_transition_idle_fault_detected():
    cell = CellController()

    cell.transition("fault_detected")

    assert cell.state == "FAULT"


def test_transition_fault_reset():
    cell = CellController()

    cell.transition("fault_detected")
    cell.transition("reset")

    assert cell.state == "IDLE"


def test_transition_fault_estop():
    cell = CellController()

    cell.transition("fault_detected")
    cell.transition("estop_pressed")

    assert cell.state == "EMERGENCY_STOP"


def test_transition_fault_estop():
    cell = CellController()

    cell.transition("fault_detected")
    cell.transition("estop_pressed")
    cell.transition("estop_released")

    assert cell.state == "IDLE"

### 금지 전이

def test_transition_running_shutdown_keeps_state():
    cell = CellController()

    cell.transition("start") 
    cell.transition("shutdown") 

    assert cell.state == "RUNNING"


def test_transition_running_start_keeps_state():
    cell = CellController()

    cell.transition("start")
    cell.transition("start") 

    assert cell.state == "RUNNING"


def test_transition_running_start_keeps_state():
    cell = CellController()

    cell.transition("start")
    cell.transition("reset") 

    assert cell.state == "RUNNING"


def test_transition_fault_start_keeps_state():
    cell = CellController()

    cell.transition("fault_detected") 
    cell.transition("start")         

    assert cell.state == "FAULT"


def test_transition_shutdown_fault_detected_keeps_state():
    cell = CellController()

    cell.transition("shutdown")      
    cell.transition("fault_detected") 

    assert cell.state == "SHUTDOWN"


def test_transition_shutdown_fault_detected_keeps_state():
    cell = CellController()

    cell.transition("fault_detected")      
    cell.transition("estop_pressed") 
    cell.transition("start")   

    assert cell.state == "EMERGENCY_STOP"