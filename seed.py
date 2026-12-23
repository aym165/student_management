"""Adds 12 fake students so the table is not empty (handy for testing and demos).

Safe to run more than once: INSERT OR IGNORE skips anything that already exists,
and nothing is ever deleted or overwritten.
"""
from student_management import get_connection

# (student_id, name, gender, age, department, year, phone, email)
STUDENTS = [
    ("CSC/0001/26", "Abel Tesfaye", "Male", 18, "Computer Science", "Year 1", "0911000001", "abel.tesfaye@example.com"),
    ("CSC/0002/25", "Selam Bekele", "Female", 19, "Computer Science", "Year 2", "0911000002", "selam.bekele@example.com"),
    ("ITE/0003/24", "Dawit Alemu", "Male", 20, "Information Technology", "Year 3", "0911000003", "dawit.alemu@example.com"),
    ("ITE/0004/23", "Hanna Girma", "Female", 21, "Information Technology", "Year 4", "0911000004", "hanna.girma@example.com"),
    ("ENG/0005/26", "Yonas Kebede", "Male", 18, "Engineering", "Year 1", "0911000005", "yonas.kebede@example.com"),
    ("ENG/0006/22", "Meron Haile", "Female", 23, "Engineering", "Year 5", "0911000006", "meron.haile@example.com"),
    ("BUS/0007/25", "Samuel Worku", "Male", 19, "Business", "Year 2", "0911000007", "samuel.worku@example.com"),
    ("BUS/0008/24", "Rahel Mekonnen", "Female", 20, "Business", "Year 3", "0911000008", "rahel.mekonnen@example.com"),
    ("MED/0009/23", "Bethlehem Tadesse", "Female", 22, "Medicine", "Year 4", "0911000009", "bethlehem.tadesse@example.com"),
    ("MED/0010/22", "Kaleb Assefa", "Male", 24, "Medicine", "Year 5", "0911000010", "kaleb.assefa@example.com"),
    ("LAW/0011/26", "Tigist Negash", "Female", 18, "Law", "Year 1", "0911000011", "tigist.negash@example.com"),
    ("EDU/0012/25", "Henok Desta", "Male", 19, "Education", "Year 2", "0911000012", "henok.desta@example.com"),
]


def main():
    conn = get_connection()
    added = 0
    for student in STUDENTS:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO students VALUES (?,?,?,?,?,?,?,?)", student)
        added += cursor.rowcount        # 1 if inserted, 0 if it already existed
    conn.commit()
    conn.close()
    print(f"Added {added} new student(s). {len(STUDENTS) - added} already existed.")


if __name__ == "__main__":
    main()