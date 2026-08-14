'''from robotcell.rules import can_start, start_cell

def test_can_start_idle_and_safe():
    result = can_start("IDLE", False, False) 
    assert result == True

def test_can_start_running():
    result = can_start("RUNNING", False, False)
    assert result == False

def test_can_start_idle_and_fault():
    result = can_start("IDLE", True, False)
    assert result == False

def test_can_start_idle_and_e_stop():
    result = can_start("IDLE", False, True)
    assert result == False

def test_start_cell_success():
    result = start_cell("IDLE", False, False)
    assert result == "RUNNING"


def test_start_cell_failure_keeps_state():
    result = start_cell("IDLE", True, False)
    assert result == "IDLE"'''