from robotcell.rules import get_next_state



class CellController:
    def __init__(self):
        self.state = "IDLE"

    def transition(self, event):
        next_state = get_next_state(self.state, event)

        if next_state is not None:
            self.state = next_state

        return self.state