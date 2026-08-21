from robotcell.rules import get_next_state
from robotcell.components import (
    Product,
    ProductStage,
    ProductLocation,
    Sensor,
    Conveyor,
    BoxStation,
    RobotArm,
    FaultCode,
)


class CellController:
    def __init__(self):
        self.state = "IDLE"
        self.product: Product | None = None

        self.sensor1 = Sensor("sensor1")
        self.sensor2 = Sensor("sensor2")
        self.sensor3 = Sensor("sensor3")

        self.conveyor1 = Conveyor("conveyor1")
        self.conveyor2 = Conveyor("conveyor2")

        self.precheck_box = BoxStation("precheck_box")
        self.process_box = BoxStation("process_box")
        self.final_check_box = BoxStation("final_check_box")

        self.robot_arm = RobotArm()

        self.fault_code = FaultCode.NONE
        self.fault_source = None

    # -------------------------
    # Cell state
    # -------------------------

    def transition(self, event):
        next_state = get_next_state(self.state, event)

        if next_state is not None:
            self.state = next_state

        return self.state

    # -------------------------
    # Preflight
    # -------------------------

    def sensors_ready(self):
        return (
            self.sensor1.self_check()
            and self.sensor2.self_check()
            and self.sensor3.self_check()
        )

    def conveyors_ready(self):
        return (
            self.conveyor1.self_check()
            and self.conveyor2.self_check()
        )

    def inspection_boxes_ready(self):
        return (
            self.precheck_box.is_ready()
            and self.final_check_box.is_ready()
        )

    def robot_and_process_ready(self):
        return (
            self.robot_arm.is_ready()
            and self.process_box.is_ready()
        )

    def preflight_check(self):
        return (
            self.sensors_ready()
            and self.conveyors_ready()
            and self.inspection_boxes_ready()
            and self.robot_and_process_ready()
        )

    def stop_all_conveyors(self):
        self.conveyor1.stop()
        self.conveyor2.stop()

    # -------------------------
    # Normal Cycle
    # -------------------------

    def start(self):
        if self.state != "IDLE":
            return False

        if not self.preflight_check():
            self.stop_all_conveyors()
            self.transition("fault_detected")
            return False

        self.transition("start")
        return True


    def receive_product(self, product):
        if self.state != "RUNNING":
            return False

        if self.product is not None:
            return False

        self.product = product

        if not self.conveyor1.start():
            self.transition("fault_detected")
            return False

        return True

    def on_sensor1_detected(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.INFEED:
            return False

        if not self.sensor1.detect():
            return False

        product.location = ProductLocation.SENSOR1
        self.conveyor1.stop()

        if not self.precheck_box.is_ready():
            return False

        if not self.robot_arm.move(
            product,
            ProductLocation.PRECHECK_BOX,
        ):
            return self.enter_fault(
                FaultCode.ROBOT_ARM_MOVE_FAILED,
                "robot_arm",
            )

        if not self.precheck_box.receive_product():
            return False

        self.sensor1.clear()
        product.stage = ProductStage.PRECHECK

        return True

    def start_precheck(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.PRECHECK:
            return False

        if product.location is not ProductLocation.PRECHECK_BOX:
            return False

        if not self.sensor2.detect():
            return False

        return self.precheck_box.start_work()

    def complete_precheck(self, passed=True):
        product = self.product

        if product is None:
            return False

        if not self.precheck_box.finish_work():
            return False

        self.sensor2.clear()

        if not passed:
            product.stage = ProductStage.REJECTED
            return False

        product.stage = ProductStage.PRECHECK_DONE

        return True

    def move_to_process_box(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.PRECHECK_DONE:
            return False

        if not self.process_box.is_ready():
            return False

        if not self.robot_arm.move(
            product,
            ProductLocation.PROCESS_BOX,
        ):
            return self.enter_fault(
                FaultCode.ROBOT_ARM_MOVE_FAILED,
                "robot_arm",
            )

        self.precheck_box.release_product()

        if not self.process_box.receive_product():
            return False

        return True

    def start_process(self):
        product = self.product

        if product is None:
            return False

        if product.location is not ProductLocation.PROCESS_BOX:
            return False

        if not self.process_box.start_work():
            return False

        product.stage = ProductStage.PROCESSING

        return True

    def complete_process(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.PROCESSING:
            return False

        if not self.process_box.finish_work():
            return False

        product.stage = ProductStage.PROCESS_DONE

        return True

    def move_to_outfeed(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.PROCESS_DONE:
            return False

        if not self.robot_arm.move(
            product,
            ProductLocation.SENSOR3,
        ):
            return self.enter_fault(
                FaultCode.ROBOT_ARM_MOVE_FAILED,
                "robot_arm",
            )

        self.process_box.release_product()

        return True

    def on_sensor3_detected(self):
        product = self.product

        if product is None:
            return False

        if product.location is not ProductLocation.SENSOR3:
            return False

        if not self.sensor3.detect():
            return False

        if not self.final_check_box.is_ready():
            return False

        if not self.conveyor2.start():
            return False

        product.location = ProductLocation.FINAL_CHECK_BOX
        product.stage = ProductStage.FINAL_CHECK

        if not self.final_check_box.receive_product():
            return False

        self.sensor3.clear()

        return True

    def start_final_check(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.FINAL_CHECK:
            return False

        return self.final_check_box.start_work()

    def complete_final_check(self, passed=True):
        product = self.product

        if product is None:
            return False

        if not self.final_check_box.finish_work():
            return False

        if not passed:
            product.stage = ProductStage.REJECTED
            self.conveyor2.stop()
            return False

        self.final_check_box.release_product()

        product.stage = ProductStage.FINAL_CHECK_DONE
        product.location = ProductLocation.COMPLETE_STATION

        self.conveyor2.stop()

        return True

    def complete_cycle(self):
        product = self.product

        if product is None:
            return False

        if product.stage is not ProductStage.FINAL_CHECK_DONE:
            return False

        if product.location is not ProductLocation.COMPLETE_STATION:
            return False

        if not self.robot_arm.move(
            product,
            ProductLocation.COMPLETE_BOX,
        ):
            return self.enter_fault(
                FaultCode.ROBOT_ARM_MOVE_FAILED,
                "robot_arm",
            )

        product.stage = ProductStage.COMPLETE

        self.stop_all_conveyors()
        self.transition("cycle_complete")
        self.product = None

        return True


    def enter_fault(self, fault_code, source):
        self.stop_all_conveyors()

        self.fault_code = fault_code
        self.fault_source = source

        self.transition("fault_detected")

        return False

    def on_sensor_timeout(self, sensor_name):
        if self.state != "RUNNING":
            return False

        if sensor_name != "sensor1":
            return False

        if self.product is None:
            return False

        if not self.conveyor1.running:
            return False

        return self.enter_fault(
        FaultCode.SENSOR_TIMEOUT,
        sensor_name,
    )

    def robot_arm_move_faild(self):
        return self.enter_fault(
        FaultCode.ROBOT_ARM_MOVE_FAILED,
        "robot_arm",
    )