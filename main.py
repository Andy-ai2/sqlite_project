import sqlite3

dbConn = None


def dbConnection():
    global dbConn
    if dbConn is None:
        dbConn = sqlite3.connect(r"C:\Users\user\uv\sqlite_project\test.db")


def createTable():
    dbConnection()
    dbCursor = dbConn.cursor()
    sqlStr = """
    SELECT count(name)
    FROM sqlite_master
    WHERE type='table' AND name='Students';
    """
    dbCursor.execute(sqlStr)

    if dbCursor.fetchone()[0] == 1:
        print("Table 'Students' already exists.")
    else:
        sqlStr = """
        CREATE TABLE Students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            address TEXT
        );
        """
        dbCursor.execute(sqlStr)
        dbConn.commit()
        print("Table 'Students' created.")


def get_int_input(prompt):
    while True:
        value = input(prompt).strip()
        try:
            return int(value)
        except ValueError:
            print("[格式錯誤] 請輸入有效的數字格式（例如：1, 2, 3）！")


def get_non_empty_input(prompt, field_name):
    while True:
        value = input(prompt).strip()
        if value == "":
            print(f"[錯誤] {field_name} 不可為空！")
        else:
            return value


def email_exists(email):
    dbConnection()
    dbCursor = dbConn.cursor()
    dbCursor.execute("SELECT * FROM Students WHERE email = ?", (email,))
    return dbCursor.fetchone() is not None


def find_student_by_id(student_id):
    dbConnection()
    dbCursor = dbConn.cursor()
    dbCursor.execute("SELECT * FROM Students WHERE id = ?", (student_id,))
    return dbCursor.fetchone()


def insert_student(name, gender, department, email, phone, address):
    dbConnection()

    if name.strip() == "":
        print("[錯誤] 姓名不可為空！")
        return

    if gender.strip() == "":
        print("[錯誤] 性別不可為空！")
        return

    if department.strip() == "":
        print("[錯誤] 系所不可為空！")
        return

    if email.strip() == "":
        print("[錯誤] Email 不可為空！")
        return

    if phone.strip() == "":
        print("[錯誤] 電話不可為空！")
        return

    if email_exists(email):
        print(f"[錯誤] Email '{email}' 已經被註冊過，請確認後再試！")
        return

    dbCursor = dbConn.cursor()
    dbCursor.execute(
        """
        INSERT INTO Students (name, gender, department, email, phone, address)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (name, gender, department, email, phone, address),
    )
    dbConn.commit()
    print(f"[成功] 已新增學生 '{name}' 的資料。")


def list_all_students():
    dbConnection()
    dbCursor = dbConn.cursor()
    dbCursor.execute(
        "SELECT id, name, gender, department, email, phone, address FROM Students"
    )
    students = dbCursor.fetchall()

    if not students:
        print("[提示] 目前沒有任何學生資料。")
        return

    print("\n===  所有學生資料 ===")
    print("-" * 110)
    print(
        f"{'ID':<5}{'姓名':<12}{'性別':<10}{'系所':<15}{'Email':<28}{'電話':<15}{'地址'}"
    )
    print("-" * 110)

    for student in students:
        student_id, name, gender, department, email, phone, address = student
        address = address if address else "無"
        print(
            f"{student_id:<5}{name:<12}{gender:<10}{department:<15}{email:<28}{phone:<15}{address}"
        )

    print("-" * 110)


def update_student(student_id, new_phone, new_address):
    dbConnection()
    dbCursor = dbConn.cursor()

    student = find_student_by_id(student_id)
    if not student:
        print("[錯誤] 查無此學生資料。")
        return

    old_phone = student[5]
    old_address_raw = student[7]

    final_phone = old_phone if new_phone.strip() == "" else new_phone.strip()
    final_address = (
        old_address_raw if new_address.strip() == "" else new_address.strip()
    )

    dbCursor.execute(
        """
        UPDATE Students
        SET phone = ?, address = ?
        WHERE id = ?
        """,
        (final_phone, final_address, student_id),
    )
    dbConn.commit()

    print(f"[成功] 已成功更新學號 {student_id} 的聯絡資訊。")


def delete_student(student_id):
    dbConnection()
    dbCursor = dbConn.cursor()
    dbCursor.execute("DELETE FROM Students WHERE id = ?", (student_id,))
    dbConn.commit()

    if dbCursor.rowcount > 0:
        print(f"[成功] 已刪除學生 ID: {student_id} 的資料。")
    else:
        print("[錯誤] 查無此學生資料。")


def department_statistics():
    dbConnection()
    dbCursor = dbConn.cursor()
    dbCursor.execute(
        """
        SELECT department, COUNT(*)
        FROM Students
        GROUP BY department
        ORDER BY COUNT(*) DESC, department ASC
        """
    )
    results = dbCursor.fetchall()

    if not results:
        print("[提示] 目前沒有任何資料可統計。")
        return

    print("\n===  系所人數統計 ===")
    print(f"{'系所名稱':<20} | {'人數'}")
    print("-" * 30)

    for department, count in results:
        print(f"{department:<20} | {count}")

    print("-" * 30)


def fuzzy_search(keyword):
    dbConnection()
    dbCursor = dbConn.cursor()
    like_keyword = f"%{keyword}%"

    dbCursor.execute(
        """
        SELECT id, name, department, address
        FROM Students
        WHERE name LIKE ? OR address LIKE ?
        """,
        (like_keyword, like_keyword),
    )
    results = dbCursor.fetchall()

    if not results:
        print(f"[提示] 找不到與關鍵字 '{keyword}' 相關的資料。")
        return

    print(f"\n===  搜尋結果（關鍵字：'{keyword}'）===")
    for student_id, name, department, address in results:
        address = address if address else "無"
        print(f"ID: {student_id} | 姓名: {name} | 系所: {department} | 地址: {address}")


def show_student_detail(student_id):
    student = find_student_by_id(student_id)

    if not student:
        print("[錯誤] 查無此學生資料。")
        return

    student_id, name, gender, department, email, phone, created_at, address = student
    address = address if address else "無"

    print(f"\n===  學生詳細資料（ID: {student_id}）===")
    print(f"姓名     : {name}")
    print(f"性別     : {gender}")
    print(f"系所     : {department}")
    print(f"Email    : {email}")
    print(f"電話     : {phone}")
    print(f"地址     : {address}")
    print(f"建檔時間 : {created_at}")
    print("=" * 32)


def show_menu():
    print("\n==================================================")
    print(" 學生學籍管理系統 ")
    print("==================================================")
    print("【基礎維護】")
    print("1. 新增學生資料")
    print("2. 列出所有學生")
    print("3. 修改學生資料（電話/地址）")
    print("4. 刪除學生資料")
    print("【進階功能】")
    print("5. 系所人數統計")
    print("6. 關鍵字模糊搜尋（姓名/地址）")
    print("7. 查詢單筆詳細資料（依 ID）")
    print("--------------------------------------------------")
    print("0. 登出並關閉系統")
    print("==================================================")


def main():
    createTable()

    while True:
        show_menu()
        choice = input(" 請選擇功能操作（0-7）: ").strip()

        if choice == "1":
            print("\n=== 新增學生資料 ===")
            name = get_non_empty_input("輸入姓名: ", "姓名")
            gender = get_non_empty_input("輸入性別: ", "性別")
            department = get_non_empty_input("輸入系所: ", "系所")
            email = get_non_empty_input("輸入 Email: ", "Email")
            phone = get_non_empty_input("輸入電話: ", "電話")
            address = input("輸入地址（選填，可直接按 Enter）: ").strip()

            insert_student(name, gender, department, email, phone, address)

        elif choice == "2":
            list_all_students()

        elif choice == "3":
            print("\n=== 修改學生資料 ===")
            student_id = get_int_input("請輸入學生的 ID: ")

            student = find_student_by_id(student_id)
            if not student:
                print("[錯誤] 查無此學生資料。")
                continue

            student_name = student[1]
            old_phone = student[5]
            old_address = student[7] if student[7] else "無"

            print(f"\n[目前學生] {student_name} (ID: {student_id})")
            print(f"原電話: {old_phone} | 原地址: {old_address}")

            new_phone = input("請輸入新電話（若不修改請直接按 Enter）: ")
            new_address = input("請輸入新地址（若不修改請直接按 Enter）: ")

            update_student(student_id, new_phone, new_address)

        elif choice == "4":
            print("\n=== 刪除學生資料 ===")
            student_id = get_int_input("請輸入要刪除的學生 ID: ")

            student = find_student_by_id(student_id)
            if not student:
                print("[錯誤] 查無此學生資料。")
                continue

            student_name = student[1]
            confirm = (
                input(f"[警告] 您確定要刪除學生 '{student_name}' 的資料嗎？(Y/N): ")
                .strip()
                .upper()
            )

            if confirm == "Y":
                delete_student(student_id)
            elif confirm == "N":
                print("[提示] 已取消刪除。")
            else:
                print("[提示] 輸入無效，已取消刪除。")

        elif choice == "5":
            department_statistics()

        elif choice == "6":
            print("\n=== 關鍵字模糊搜尋 ===")
            keyword = get_non_empty_input("請輸入搜尋關鍵字: ", "搜尋關鍵字")
            fuzzy_search(keyword)

        elif choice == "7":
            print("\n=== 查詢單筆詳細資料 ===")
            student_id = get_int_input("請輸入要查詢的學生 ID: ")
            show_student_detail(student_id)

        elif choice == "0":
            print("系統已關閉，再見。")
            break

        else:
            print("[格式錯誤] 請輸入有效的選單編號（0-7）！")

    if dbConn:
        dbConn.close()


if __name__ == "__main__":
    main()
