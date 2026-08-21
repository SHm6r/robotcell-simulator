# 프로젝트 목적
생산 셀의 상태, 공정 순서, 고장 발생, 복구 정책을 파이썬으로 모사하는 결정론적 CLI 시뮬레이터

# 작동 시나리오
## 정상 운전 시나리오
IDLE > start command > 시작 조건 확인 > RUNNING > 공정 수행 > cycle complete > IDLE

## 고장 시나리오
RUNNING > FAULT > pause > 문제 해결 > reset > IDLE > start command > 시작 조건 확인 > RUNNING
estop_pressed > 문제 해결 > estop_released > reset > IDLE
# 사용자
자동화/로봇 셀의 상태 기반 제어와 고장 복구 로직을 학습하거나 검증하려는 개발자·학습자

# v1.0 완료 기준
Included 목록에 있는 기능을 test 할 수 있는, 필요한 가상환경에서 Error 없이 simulration에 성공할때

# Function
## 포함 기능
- Cell 상태 관리
- 정상 공정 진행
- Sensor timeout
- Conveyor jam
- Grip failure
- Emergency stop
- Fault recovery
- Event logging
- CLI command interface
- pytest 기반 테스트

## 제외 기능
- 실제 PLC 통신
- 실제 Robot 통신
- ROS2
- GUI
- Database
- Vision/AI

# LIST : Cell State, Product Stage, Event / Command, State Rule
## Cell State
IDLE
RUNNING
PAUSED
FAULT
EMERGENCY_STOP
SHUTDOWN

## Product Stage
INFEED
PRECHECK
PRECHECK_DONE
WAITING_PROCESS
PROCESSING
PROCESS_DONE
OUTFEED
FINAL_CHECK
FINAL_CHECK_DONE
COMPLETE
REJECTED

## Product Location
CONVEYOR1_INFEED
SENSOR1
PRECHECK_BOX
PROCESS_BOX
SENSOR3
FINAL_CHECK_BOX
COMPLETE_STATION
COMPLETE_BOX
STOP_BOX

## Event / Command
start
pause
resume
reset
shutdown
fault_detected
estop_pressed
estop_released

## State Rule (허용 전이, 금지 전이)
### Allowed
SHUTDOWN + start → IDLE
IDLE + shutdown → SHUTDOWN
IDLE + start → RUNNING
RUNNING + pause → PAUSED
PAUSED + resume → RUNNING
IDLE + fault_detected → FAULT
RUNNING + fault_detected → FAULT
FAULT + reset → IDLE
FAULT + estop_pressed → EMERGENCY_STOP
EMERGENCY_STOP + estop_released → IDLE

### Not Allowed
EMERGENCY_STOP + start
FAULT + start
RUNNING + reset
RUNNING + shutdown
SHUTDOWN + fault_detected