def can_start(state, has_fault, e_stop):
    if state == "IDLE" and not has_fault and not e_stop:
        return True
    else:
        return False


def start_cell(state, has_fault, e_stop):
    if can_start(state, has_fault, e_stop):
        return "RUNNING"
    else:
        return state