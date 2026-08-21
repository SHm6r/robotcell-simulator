from robotcell.controller import CellController
from robotcell.components import (
    Product,
    ProductStage,
    ProductLocation,
    FaultCode,
)


def test_sensor1_timeout_enters_fault():
    cell = CellController()
    product = Product(product_id=1)

    # Cell 정상 기동
    assert cell.start() is True

    # Product 유입
    assert cell.receive_product(product) is True
    assert cell.conveyor1.running is True

    # Sensor1 감지가 안 되고 timeout 발생
    result = cell.on_sensor_timeout("sensor1")

    assert result is False

    # Cell Fault
    assert cell.state == "FAULT"
    assert cell.fault_code is FaultCode.SENSOR_TIMEOUT
    assert cell.fault_source == "sensor1"

    # Conveyor 안전 정지
    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    # Product 정보 보존
    assert product.stage is ProductStage.INFEED
    assert product.location is ProductLocation.CONVEYOR1_INFEED

def test_sensor1_detection_continues_normal_cycle():
    cell = CellController()
    product = Product(product_id=1)

    cell.start()
    cell.receive_product(product)

    result = cell.on_sensor1_detected()

    assert result is True
    assert cell.state == "RUNNING"
    assert cell.fault_code is FaultCode.NONE

    assert product.stage is ProductStage.PRECHECK
    assert product.location is ProductLocation.PRECHECK_BOX


def test_robot_move_to_precheck_fails():
    cell = CellController()
    product = Product(product_id=1)

    assert cell.start() is True
    assert cell.receive_product(product) is True

    # Cell 시작 후 RobotArm 고장 발생
    cell.robot_arm.healthy = False

    result = cell.on_sensor1_detected()

    assert result is False

    assert cell.state == "FAULT"
    assert cell.fault_code is FaultCode.ROBOT_ARM_MOVE_FAILED
    assert cell.fault_source == "robot_arm"

    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    assert product.stage is ProductStage.INFEED
    assert product.location is ProductLocation.SENSOR1

    assert cell.precheck_box.occupied is False

def test_robot_move_to_process_box_fails():
    cell = CellController()
    product = Product(product_id=1)

    assert cell.start() is True
    assert cell.receive_product(product) is True

    assert cell.on_sensor1_detected() is True
    assert cell.start_precheck() is True
    assert cell.complete_precheck(passed=True) is True

    assert product.stage is ProductStage.PRECHECK_DONE
    assert product.location is ProductLocation.PRECHECK_BOX

    # ProcessBox 이동 직전에 RobotArm 고장
    cell.robot_arm.healthy = False

    result = cell.move_to_process_box()

    assert result is False

    assert cell.state == "FAULT"
    assert cell.fault_code is FaultCode.ROBOT_ARM_MOVE_FAILED
    assert cell.fault_source == "robot_arm"

    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    assert product.stage is ProductStage.PRECHECK_DONE
    assert product.location is ProductLocation.PRECHECK_BOX

    assert cell.precheck_box.occupied is True
    assert cell.process_box.occupied is False

def test_robot_move_to_sensor3_fails():
    cell = CellController()
    product = Product(product_id=1)

    assert cell.start() is True
    assert cell.receive_product(product) is True

    assert cell.on_sensor1_detected() is True
    assert cell.start_precheck() is True
    assert cell.complete_precheck(passed=True) is True

    assert cell.move_to_process_box() is True
    assert cell.start_process() is True
    assert cell.complete_process() is True

    assert product.stage is ProductStage.PROCESS_DONE
    assert product.location is ProductLocation.PROCESS_BOX

    # Sensor3 이동 직전에 RobotArm 고장
    cell.robot_arm.healthy = False

    result = cell.move_to_outfeed()

    assert result is False

    assert cell.state == "FAULT"
    assert cell.fault_code is FaultCode.ROBOT_ARM_MOVE_FAILED
    assert cell.fault_source == "robot_arm"

    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    assert product.stage is ProductStage.PROCESS_DONE
    assert product.location is ProductLocation.PROCESS_BOX

    assert cell.process_box.occupied is True

def test_robot_move_to_complete_box_fails():
    cell = CellController()
    product = Product(product_id=1)

    assert cell.start() is True
    assert cell.receive_product(product) is True

    assert cell.on_sensor1_detected() is True
    assert cell.start_precheck() is True
    assert cell.complete_precheck(passed=True) is True

    assert cell.move_to_process_box() is True
    assert cell.start_process() is True
    assert cell.complete_process() is True

    assert cell.move_to_outfeed() is True
    assert cell.on_sensor3_detected() is True

    assert cell.start_final_check() is True
    assert cell.complete_final_check(passed=True) is True

    assert product.stage is ProductStage.FINAL_CHECK_DONE
    assert product.location is ProductLocation.COMPLETE_STATION

    # CompleteBox 이동 직전에 RobotArm 고장
    cell.robot_arm.healthy = False

    result = cell.complete_cycle()

    assert result is False

    assert cell.state == "FAULT"
    assert cell.fault_code is FaultCode.ROBOT_ARM_MOVE_FAILED
    assert cell.fault_source == "robot_arm"

    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    assert product.stage is ProductStage.FINAL_CHECK_DONE
    assert product.location is ProductLocation.COMPLETE_STATION

    assert cell.product is product