# Normal Cycle
Product 생성
stage = INFEED
location = CONVEYOR1_INFEED
              │
              ▼
start_cycle(product)
- preflight
- Conveyor1.start()
- Cell RUNNING
              │
              ▼
on_sensor1_detected()
- Conveyor1.stop()
- RobotArm → PrecheckBox
- stage PRECHECK
              │
              ▼
run_precheck()
- Sensor2 확인
- 1차 검사
- stage PRECHECK_DONE
              │
              ▼
move_to_process()
- RobotArm → ProcessBox
              │
              ▼
start_process()
- ProcessBox 시작
- stage PROCESSING
              │
              ▼
complete_process()
- stage PROCESS_DONE
              │
              ▼
move_to_outfeed()
- RobotArm → Sensor3 위치
              │
              ▼
on_sensor3_detected()
- Conveyor2.start()
- stage FINAL_CHECK
              │
              ▼
run_final_check()
- 최종 검사
- Complete Station 이동
- Conveyor2.stop()
- final_check_done
              │
              ▼
complete_cycle()
- RobotArm → CompleteBox
- stage COMPLETE
- Cell IDLE