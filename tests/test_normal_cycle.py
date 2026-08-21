from robotcell.controller import CellController
from robotcell.components import (
    Product,
    ProductStage,
    ProductLocation,
)


def test_normal_cycle_completes_product():
    cell = CellController()

    # -------------------------
    # CELL START
    # -------------------------

    # Product가 없어도 Cell 자체는 기동 가능
    assert cell.start() is True

    assert cell.state == "RUNNING"
    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    # -------------------------
    # PRODUCT ARRIVAL / INFEED
    # -------------------------

    product = Product(product_id=1)

    assert cell.receive_product(product) is True

    assert cell.product is product
    assert product.stage is ProductStage.INFEED
    assert product.location is ProductLocation.CONVEYOR1_INFEED

    # Product가 들어온 뒤 Conveyor1 가동
    assert cell.conveyor1.running is True

    # -------------------------
    # SENSOR1 -> PRECHECK
    # -------------------------

    assert cell.on_sensor1_detected() is True

    assert product.stage is ProductStage.PRECHECK
    assert product.location is ProductLocation.PRECHECK_BOX

    # Sensor1 도착 후 Conveyor1 정지
    assert cell.conveyor1.running is False

    # -------------------------
    # PRECHECK
    # -------------------------

    assert cell.start_precheck() is True

    assert cell.complete_precheck(passed=True) is True
    assert product.stage is ProductStage.PRECHECK_DONE

    # -------------------------
    # PRECHECK -> PROCESS BOX
    # -------------------------

    assert cell.move_to_process_box() is True

    assert product.location is ProductLocation.PROCESS_BOX

    # -------------------------
    # PROCESS
    # -------------------------

    assert cell.start_process() is True

    assert product.stage is ProductStage.PROCESSING

    assert cell.complete_process() is True

    assert product.stage is ProductStage.PROCESS_DONE

    # -------------------------
    # PROCESS BOX -> OUTFEED
    # -------------------------

    assert cell.move_to_outfeed() is True

    assert product.location is ProductLocation.SENSOR3

    # -------------------------
    # SENSOR3 -> FINAL CHECK
    # -------------------------

    assert cell.on_sensor3_detected() is True

    assert product.stage is ProductStage.FINAL_CHECK
    assert product.location is ProductLocation.FINAL_CHECK_BOX
    assert cell.conveyor2.running is True

    # -------------------------
    # FINAL CHECK
    # -------------------------

    assert cell.start_final_check() is True

    assert cell.complete_final_check(passed=True) is True

    assert product.location is ProductLocation.COMPLETE_STATION
    assert cell.conveyor2.running is False

    # -------------------------
    # COMPLETE
    # -------------------------

    assert cell.complete_cycle() is True

    assert product.stage is ProductStage.COMPLETE
    assert product.location is ProductLocation.COMPLETE_BOX

    # Cycle 종료 후 Cell 대기상태
    assert cell.state == "IDLE"

    # 모든 Conveyor 정지
    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    # RobotArm도 작업 종료 상태
    assert cell.robot_arm.state == "IDLE"
    assert cell.robot_arm.holding_product_id is None