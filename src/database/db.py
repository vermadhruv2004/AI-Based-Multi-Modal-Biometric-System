from src.database.config import supabase
import bcrypt



def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(username):
    # Check for unique username, returns false when username is already taken
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0 



def create_teacher(username, password, name):

    data = { "username" : username, "password": hash_pass(password), "name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(username, password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher
    return None


def student_login(username, password):
    username = username.strip() if username else ""

    if not username or not password:
        return None

    response = (
        supabase.table("students")
        .select("student_id, name, username, password_hash")
        .eq("username", username)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    student = response.data[0]
    stored_hash = student.get("password_hash")

    if stored_hash and check_pass(password, stored_hash):
        return {
            "student_id": student["student_id"],
            "name": student["name"],
            "username": student["username"],
        }

    return None



def admin_login(username, password):
    if not username or not password:
        return None

    response = (
        supabase.table("admins")
        .select("admin_id, username, password_hash, name")
        .eq("username", username)
        .eq("is_active", True)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    admin = response.data[0]

    if check_pass(password, admin["password_hash"]):
        # Keep the password hash out of the session state
        return {
            "admin_id": admin["admin_id"],
            "username": admin["username"],
            "name": admin["name"],
        }

    return None




def get_admin_teachers():
    response = (
        supabase.table("teachers")
        .select("teacher_id, username, name")
        .execute()
    )
    return response.data


def get_admin_subjects():
    response = (
        supabase.table("subjects")
        .select(
            "subject_id, subject_code, name, section,"
            "teachers(teacher_id, username, name),"
            "subject_students(student_id, students(student_id, name))"
        )
        .execute()
    )
    return response.data


def get_admin_attendance():
    response = (
        supabase.table("attendance_logs")
        .select(
            "id, timestamp, subject_id, student_id, is_present,"
            "subjects(name, subject_code),"
            "students(name)"
        )
        .order("timestamp", desc=True)
        .execute()
    )
    return response.data



def get_all_students():
    response = supabase.table('students').select("*").execute()
    return response.data


def student_username_exists(username, exclude_student_id=None):
    query = (
        supabase.table("students")
        .select("student_id")
        .eq("username", username)
    )
    if exclude_student_id is not None:
        query = query.neq("student_id", exclude_student_id)

    response = query.limit(1).execute()
    return bool(response.data)



def set_student_credentials(student_id, username, password):
    username = username.strip() if username else ""

    if not username or not password:
        raise ValueError("Enter both a username and password.")

    if student_username_exists(username, exclude_student_id=student_id):
        raise ValueError("That username is already in use.")

    response = (
        supabase.table("students")
        .update({
            "username": username,
            "password_hash": hash_pass(password),
        })
        .eq("student_id", student_id)
        .execute()
    )
    return response.data



def create_student(
    new_name,
    face_embedding=None,
    voice_embedding=None,
    username=None,
    password=None,
):
    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding,
    }

    if username or password:
        username = username.strip() if username else ""

        if not username or not password:
            raise ValueError("Enter both a username and password.")

        if student_username_exists(username):
            raise ValueError("That username is already in use.")

        data["username"] = username
        data["password_hash"] = hash_pass(password)

    response = supabase.table('students').insert(data).execute()
    return response.data


def create_subject(subject_code, name, section, teacher_id):
    data = {"subject_code": subject_code, "name": name, "section": section, "teacher_id": teacher_id}
    response = supabase.table("subjects").insert(data).execute()
    return response.data

def get_teacher_subjects(teacher_id):
    response = supabase.table('subjects').select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data


    for sub in subjects:
        sub['total_students'] = sub.get("subject_students", [{}])[0].get('count', 0) if sub.get('subject_students') else 0
        attendance = sub.get('attendance_logs', [])
        unique_sessions = len(set(log['timestamp'] for log in attendance))
        sub['total_classes'] = unique_sessions


        sub.pop('subject_student', None)
        sub.pop('attendance_logs', None)

    return subjects


def  enroll_student_to_subject(student_id, subject_id):
    data = {'student_id': student_id, "subject_id": subject_id}
    response= supabase.table('subject_students').insert(data).execute()
    return response.data


def  unenroll_student_to_subject(student_id, subject_id):
    response= supabase.table('subject_students').delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
    return response.data



def get_student_subjects(student_id):
    response = supabase.table('subject_students').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data


def get_student_attendance(student_id):
    response = supabase.table('attendance_logs').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data


def create_attendance(logs):
    response = supabase.table('attendance_logs').insert(logs).execute()
    return response.data

def get_attendance_for_teacher(teacher_id):
    response = supabase.table('attendance_logs').select("*, subjects!inner(*)").eq('subjects.teacher_id', teacher_id).execute()
    return response.data


def _get_all_rows(table_name, columns, page_size=1000):
    rows = []
    start = 0

    while True:
        response = (
            supabase.table(table_name)
            .select(columns)
            .range(start, start + page_size - 1)
            .execute()
        )
        page = response.data or []
        rows.extend(page)

        if len(page) < page_size:
            break
        start += page_size

    return rows


def get_admin_overview():
    """Return only directory fields needed by the administrator dashboard."""
    return {
        "teachers": _get_all_rows("teachers", "teacher_id, username, name"),
        "students": _get_all_rows("students", "student_id, name"),
        "subjects": _get_all_rows(
            "subjects", "subject_id, subject_code, name, section, teacher_id"
        ),
        "enrollments": _get_all_rows(
            "subject_students", "student_id, subject_id"
        ),
    }

