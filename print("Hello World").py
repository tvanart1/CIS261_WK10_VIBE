#Tory Artis
#CIS261
#VIBE Coding


import csv
import platform
import sys
from dataclasses import dataclass, field


@dataclass
class Student:
    name: str
    id: str
    test_scores: tuple[float, float, float]
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        self.average, self.grade = calculate_grade(*self.test_scores)


DATA_FILE = "student_grades.txt"


def get_test_score(test_number: int) -> float:
    """Prompt for one valid test score."""
    while True:
        entry = input(f"Test {test_number} score (0-100): ").strip()
        try:
            score = float(entry)
        except ValueError:
            print("Please enter a number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def calculate_grade(test1: float, test2: float, test3: float) -> tuple[float, str]:
    """Return the average score and its letter grade."""
    average = (test1 + test2 + test3) / 3

    if average >= 90:
        letter_grade = "A"
    elif average >= 80:
        letter_grade = "B"
    elif average >= 70:
        letter_grade = "C"
    elif average >= 60:
        letter_grade = "D"
    else:
        letter_grade = "F"

    return average, letter_grade


def get_test_scores() -> tuple[float, float, float]:
    """Collect exactly three test scores."""
    return (
        get_test_score(1),
        get_test_score(2),
        get_test_score(3),
    )


def display_students(records: list[Student]) -> None:
    if not records:
        print("No student records found.")
        return

    headers = [
        "Name",
        "Student ID",
        "Test 1",
        "Test 2",
        "Test 3",
        "Average",
        "Grade",
    ]
    rows = [
        [
            record.name,
            record.id,
            f"{record.test_scores[0]:.2f}",
            f"{record.test_scores[1]:.2f}",
            f"{record.test_scores[2]:.2f}",
            f"{record.average:.2f}",
            record.grade,
        ]
        for record in records
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]

    def format_row(values: list[str]) -> str:
        cells = [
            value.ljust(widths[index]) if index < 2 else value.rjust(widths[index])
            for index, value in enumerate(values)
        ]
        return " | ".join(cells)

    print(format_row(headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(format_row(row))


def display_class_statistics(records: dict[str, Student]) -> None:
    if not records:
        print("No student records available for class statistics.")
        return

    students = list(records.values())
    highest = max(students, key=lambda record: record.average)
    lowest = min(students, key=lambda record: record.average)
    class_average = sum(record.average for record in students) / len(students)

    print(
        f"Highest average: {highest.name} "
        f"({highest.id}) - {highest.average:.2f}"
    )
    print(
        f"Lowest average: {lowest.name} "
        f"({lowest.id}) - {lowest.average:.2f}"
    )
    print(f"Class average: {class_average:.2f}")


def save_records(records: dict[str, Student]) -> bool:
    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as data_file:
            writer = csv.writer(data_file, delimiter="|", lineterminator="\n")
            writer.writerows(
                [
                    student.name,
                    student.id,
                    *(f"{score:.2f}" for score in student.test_scores),
                    f"{student.average:.2f}",
                    student.grade,
                ]
                for student in records.values()
            )
    except (OSError, csv.Error) as error:
        print(f"Could not save student records to {DATA_FILE}: {error}")
        return False

    print(f"Student records saved to {DATA_FILE}.")
    return True


def load_records() -> dict[str, Student]:
    records: dict[str, Student] = {}
    try:
        with open(DATA_FILE, newline="", encoding="utf-8") as data_file:
            reader = csv.reader(data_file, delimiter="|")
            for row_number, row in enumerate(reader, start=1):
                try:
                    if len(row) != 7:
                        raise ValueError("expected 7 pipe-delimited fields")

                    name, student_id = row[0].strip(), row[1].strip()
                    if not name or not student_id:
                        raise ValueError("name and student ID are required")
                    if student_id in records:
                        raise ValueError(f"duplicate student ID {student_id!r}")

                    scores = (float(row[2]), float(row[3]), float(row[4]))
                    if any(not 0 <= score <= 100 for score in scores):
                        raise ValueError("test scores must be between 0 and 100")

                    records[student_id] = Student(name, student_id, scores)
                except (TypeError, ValueError) as error:
                    print(f"Skipping invalid record on line {row_number}: {error}")
    except FileNotFoundError:
        print(f"No saved records found in {DATA_FILE}; starting with an empty list.")
        return records
    except (OSError, csv.Error) as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")
        return records

    print(f"Loaded {len(records)} student record(s) from {DATA_FILE}.")
    return records


def get_menu_choice() -> str | None:
    prompt = "Choose 1-7, or press ESC to exit: "
    print(prompt, end="", flush=True)

    if not sys.stdin.isatty():
        choice = input().strip()
        return None if choice == "\x1b" else choice

    if platform.system() == "Windows":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    print()
    return None if choice == "\x1b" else choice


def main() -> None:
    records = load_records()

    while True:
        print("\nStudent Records")
        print("1. Add student")
        print("2. Display all students")
        print("3. Display class statistics")
        print("4. Search by student name")
        print("5. Update test scores")
        print("6. Remove a student")
        print("7. Save records")

        choice = get_menu_choice()
        if choice is None:
            save_records(records)
            print("Goodbye.")
            break

        if choice == "1":
            name = input("Student name: ").strip()
            if not name:
                print("Student name cannot be blank.")
                continue
            student_id = input("Student ID: ").strip()
            if not student_id:
                print("Student ID cannot be blank.")
                continue
            if student_id in records:
                print("That student ID is already in the records.")
                continue

            scores = get_test_scores()
            records[student_id] = Student(name, student_id, scores)
            print(f"Added {name} (ID: {student_id}).")
            save_records(records)

        elif choice == "2":
            display_students(list(records.values()))

        elif choice == "3":
            display_class_statistics(records)

        elif choice == "4":
            name = input("Student name to search for: ").strip().casefold()
            matches = [
                record
                for record in records.values()
                if record.name.casefold() == name
            ]
            if not matches:
                print("Student not found.")
            else:
                display_students(matches)

        elif choice == "5":
            student_id = input("Student ID to update: ").strip()
            record = records.get(student_id)
            if record is None:
                print("Student not found.")
                continue
            records[student_id] = Student(
                record.name,
                student_id,
                get_test_scores(),
            )
            print(f"Updated scores for {record.name}.")
            save_records(records)

        elif choice == "6":
            student_id = input("Student ID to remove: ").strip()
            record = records.pop(student_id, None)
            if record is None:
                print("Student not found.")
            else:
                print(f"Removed {record.name} (ID: {student_id}).")
                save_records(records)

        elif choice == "7":
            save_records(records)

        else:
            print("Please choose a number from 1 to 7, or press ESC to exit.")


if __name__ == "__main__":
    main()
