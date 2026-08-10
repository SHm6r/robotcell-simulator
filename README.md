# RobotCell Control & Recovery Simulator

## What is this?
생산 셀의 상태, 공정 순서, 고장 발생, 복구 정책을 파이썬으로 모사하는 결정론적 CLI 시뮬레이터

## Why am I building this?
생산 셀 제어에 사용되는 상태 전이, 공정 흐름, 고장 감지 및 복구 로직을 소프트웨어로 모델링하고 테스트하기위해.

## User
자동화/로봇 셀의 상태 기반 제어와 고장 복구 로직을 학습하거나 검증하려는 개발자·학습자

## v1.0 Scope

### Included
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

### Not Included
- 실제 PLC 통신
- 실제 Robot 통신
- ROS2
- GUI
- Database
- Vision/AI