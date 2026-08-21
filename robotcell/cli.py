from robotcell.controller import CellController
from robotcell.components import Product


def print_help():
    print(
        """
Available commands:
  check                 Equipment self-check
  start                 Start RobotCell
  status                Show current status
  pause                 Pause RobotCell
  resume                Resume RobotCell
  reset                 Reset FAULT state
  shutdown              Shutdown RobotCell
  inject product <id>   Simulate product arrival
  help                  Show command list
  quit                  Exit CLI
"""
    )


def print_status(cell):
    print()
    print(f"Cell State       : {cell.state}")

    if cell.product is None:
        print("Product          : NONE")
    else:
        print(f"Product ID       : {cell.product.product_id}")
        print(f"Product Stage    : {cell.product.stage.name}")
        print(f"Product Location : {cell.product.location.name}")

    print()
    print(
        f"Sensor1          : {'HEALTHY' if cell.sensor1.healthy else 'FAULT'}"
    )
    print(
        f"Sensor2          : {'HEALTHY' if cell.sensor2.healthy else 'FAULT'}"
    )
    print(
        f"Sensor3          : {'HEALTHY' if cell.sensor3.healthy else 'FAULT'}"
    )

    print(
        f"Conveyor1        : "
        f"{'RUNNING' if cell.conveyor1.running else 'STOPPED'} / "
        f"{'HEALTHY' if cell.conveyor1.healthy else 'FAULT'}"
    )

    print(
        f"Conveyor2        : "
        f"{'RUNNING' if cell.conveyor2.running else 'STOPPED'} / "
        f"{'HEALTHY' if cell.conveyor2.healthy else 'FAULT'}"
    )

    print(
        f"RobotArm         : "
        f"{cell.robot_arm.state} / "
        f"{'HEALTHY' if cell.robot_arm.healthy else 'FAULT'}"
    )

    print(
        f"PrecheckBox      : "
        f"{'HEALTHY' if cell.precheck_box.healthy else 'FAULT'}"
    )

    print(
        f"ProcessBox       : "
        f"{'HEALTHY' if cell.process_box.healthy else 'FAULT'}"
    )

    print(
        f"FinalCheckBox    : "
        f"{'HEALTHY' if cell.final_check_box.healthy else 'FAULT'}"
    )

    print(f"Fault Code       : {cell.fault_code.name}")

    if cell.fault_source is not None:
        print(f"Fault Source     : {cell.fault_source}")

    print()


def run_cli():
    cell = CellController()

    print("RobotCell Simulator")
    print("Type 'help' to see available commands.")

    while True:
        user_input = input("RobotCell> ").strip()

        if not user_input:
            continue

        parts = user_input.split()
        command = parts[0].lower()

        if command == "help":
            print_help()

        elif command == "check":
            if cell.preflight_check():
                print("Preflight check: PASS")
            else:
                print("Preflight check: FAIL")

        elif command == "start":
            if cell.start():
                print("Cell started.")
                print(f"State: {cell.state}")
            else:
                print("Start rejected.")
                print(f"State: {cell.state}")

        elif command == "status":
            print_status(cell)

        elif command == "pause":
            previous_state = cell.state
            cell.transition("pause")

            if cell.state != previous_state:
                print(f"State: {cell.state}")
            else:
                print(f"Pause rejected. State: {cell.state}")

        elif command == "resume":
            previous_state = cell.state
            cell.transition("resume")

            if cell.state != previous_state:
                print(f"State: {cell.state}")
            else:
                print(f"Resume rejected. State: {cell.state}")

        elif command == "reset":
            previous_state = cell.state
            cell.transition("reset")

            if cell.state != previous_state:
                print(f"State: {cell.state}")
            else:
                print(f"Reset rejected. State: {cell.state}")

        elif command == "shutdown":
            previous_state = cell.state
            cell.transition("shutdown")

            if cell.state != previous_state:
                print(f"State: {cell.state}")
            else:
                print(f"Shutdown rejected. State: {cell.state}")

        elif command == "inject":
            if len(parts) != 3:
                print("Usage:")
                print("  inject product <id>")
                print("  inject fault sensor_timeout")
                continue

            if parts[1].lower() == "product":
                try:
                    product_id = int(parts[2])
                except ValueError:
                    print("Product ID must be an integer.")
                    continue

                product = Product(product_id=product_id)

                if cell.receive_product(product):
                    print(f"Product #{product_id} arrived.")
                    print("Conveyor1 started.")
                else:
                    print("Product injection rejected.")

            elif (
                parts[1].lower() == "fault"
                and parts[2].lower() == "sensor_timeout"
            ):
                result = cell.on_sensor_timeout("sensor1")

                if result is False and cell.state == "FAULT":
                    print("Fault injected: SENSOR_TIMEOUT")
                    print("Source: sensor1")
                    print("Cell State: FAULT")
                else:
                    print("Sensor timeout injection rejected.")

            else:
                print("Usage:")
                print("  inject product <id>")
                print("  inject fault sensor_timeout")

        elif command == "quit":
            print("CLI terminated.")
            break

        else:
            print(f"Wrong command: {command}")
            print("Type 'help' to see available commands.")


if __name__ == "__main__":
    run_cli()