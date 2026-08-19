from robotcell.controller import CellController
from robotcell.components import (
    Product,
    ProductStage,
    ProductLocation,
)


def test_normal_cycle_completes_product():
    cell = CellController()
    product = Product(product_id=1)

    assert cell.load_product(product) is True

    # INFEED
    assert cell.start_cycle() is True
    assert cell.state == "RUNNING"
    assert cell.conveyor1.running is True
    assert product.stage is ProductStage.INFEED

    # SENSOR1 -> PRECHECK
    assert cell.on_sensor1_detected() is True
    assert product.stage is ProductStage.PRECHECK
    assert product.location is ProductLocation.PRECHECK_BOX
    assert cell.conveyor1.running is False

    # PRECHECK
    assert cell.start_precheck() is True
    assert cell.complete_precheck(passed=True) is True
    assert product.stage is ProductStage.PRECHECK_DONE

    # PROCESS BOX 이동
    assert cell.move_to_process_box() is True
    assert product.location is ProductLocation.PROCESS_BOX

    # PROCESS
    assert cell.start_process() is True
    assert product.stage is ProductStage.PROCESSING

    assert cell.complete_process() is True
    assert product.stage is ProductStage.PROCESS_DONE

    # OUTFEED 위치로 이동
    assert cell.move_to_outfeed() is True
    assert product.location is ProductLocation.SENSOR3

    # FINAL CHECK
    assert cell.on_sensor3_detected() is True
    assert product.stage is ProductStage.FINAL_CHECK
    assert product.location is ProductLocation.FINAL_CHECK_BOX
    assert cell.conveyor2.running is True

    assert cell.start_final_check() is True
    assert cell.complete_final_check(passed=True) is True
    assert product.location is ProductLocation.COMPLETE_STATION
    assert cell.conveyor2.running is False

    # COMPLETE
    assert cell.complete_cycle() is True

    assert product.stage is ProductStage.COMPLETE
    assert product.location is ProductLocation.COMPLETE_BOX

    assert cell.state == "IDLE"

    assert cell.conveyor1.running is False
    assert cell.conveyor2.running is False

    assert cell.robot_arm.state == "IDLE"
    assert cell.robot_arm.holding_product_id is None