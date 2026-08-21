from dataclasses import dataclass
from enum import Enum, auto


class ProductStage(Enum):
    INFEED = auto()
    PRECHECK = auto()
    PRECHECK_DONE = auto()
    PROCESSING = auto()
    PROCESS_DONE = auto()
    FINAL_CHECK = auto()
    FINAL_CHECK_DONE = auto()
    COMPLETE = auto()
    REJECTED = auto()


class ProductLocation(Enum):
    CONVEYOR1_INFEED = auto()
    SENSOR1 = auto()
    PRECHECK_BOX = auto()
    PROCESS_BOX = auto()
    SENSOR3 = auto()
    FINAL_CHECK_BOX = auto()
    COMPLETE_STATION = auto()
    COMPLETE_BOX = auto()
    STOP_BOX = auto()


class FaultCode(Enum):
    NONE = auto()
    SENSOR_TIMEOUT = auto()
    ROBOT_ARM_MOVE_FAILED = auto()


@dataclass
class Product:
    product_id: int
    stage: ProductStage = ProductStage.INFEED
    location: ProductLocation = ProductLocation.CONVEYOR1_INFEED


@dataclass
class Sensor:
    name: str
    healthy: bool = True
    detected: bool = False

    def self_check(self):
        return self.healthy

    def detect(self):
        if not self.healthy:
            return False

        self.detected = True
        return True

    def clear(self):
        self.detected = False


@dataclass
class Conveyor:
    name: str
    healthy: bool = True
    running: bool = False

    def self_check(self):
        return self.healthy

    def start(self):
        if not self.healthy:
            return False

        self.running = True
        return True

    def stop(self):
        self.running = False


@dataclass
class BoxStation:
    name: str
    healthy: bool = True
    door_closed: bool = True
    foreign_object: bool = False
    occupied: bool = False
    busy: bool = False

    def is_safe(self):
        return (
            self.healthy
            and self.door_closed
            and not self.foreign_object
        )

    def is_ready(self):
        return (
            self.is_safe()
            and not self.occupied
            and not self.busy
        )

    def receive_product(self):
        if not self.is_ready():
            return False

        self.occupied = True
        return True

    def start_work(self):
        if not self.is_safe():
            return False

        if not self.occupied or self.busy:
            return False

        self.busy = True
        return True

    def finish_work(self):
        if not self.busy:
            return False

        self.busy = False
        return True

    def release_product(self):
        if not self.occupied or self.busy:
            return False

        self.occupied = False
        return True


@dataclass
class RobotArm:
    healthy: bool = True
    state: str = "IDLE"
    holding_product_id: int | None = None

    def is_ready(self):
        return (
            self.healthy
            and self.state == "IDLE"
            and self.holding_product_id is None
        )

    def move(self, product, destination):
        if not self.is_ready():
            return False

        self.state = "MOVING"
        self.holding_product_id = product.product_id

        product.location = destination

        self.holding_product_id = None
        self.state = "IDLE"

        return True