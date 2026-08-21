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