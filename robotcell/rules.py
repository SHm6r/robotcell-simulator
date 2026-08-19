TRANSITIONS = {
    ("SHUTDOWN", "start"): "IDLE",
    ("IDLE", "shutdown"): "SHUTDOWN",
    ("IDLE", "start"): "RUNNING",
    ("RUNNING", "pause"): "PAUSED",
    ("PAUSED", "resume"): "RUNNING",
    ("IDLE", "fault_detected"): "FAULT",
    ("RUNNING", "fault_detected"): "FAULT",
    ("FAULT", "reset"): "IDLE",
    ("FAULT", "estop_pressed"): "EMERGENCY_STOP",
    ("EMERGENCY_STOP", "estop_released"): "IDLE",

    # Normal single-product cycle 정상 종료
    ("RUNNING", "cycle_complete"): "IDLE",
}


def can_transition(state, event):
    return (state, event) in TRANSITIONS


def get_next_state(state, event):
    return TRANSITIONS.get((state, event))