<<<<<<< HEAD
# SnapClass — AI Attendance System

SnapClass is a Streamlit attendance application for students, teachers, and administrators. It combines face matching, optional voice matching, subject enrollment, attendance review, and attendance analytics backed by Supabase.

> **Project status:** This is a student project/prototype. Face and voice recognition can make mistakes. Teachers should review the proposed attendance before saving it.

## Features

- **Student portal:** Sign in with face matching or username and password, register a profile, enroll in subjects with a subject code, and view attendance.
- **Teacher portal:** Register or sign in, create and share subjects, capture or upload classroom photos, review face-based attendance, optionally analyze classroom audio, and view attendance records.
- **Administrator portal:** Review teacher, student, subject, and roster information; view attendance summaries and charts; filter records by subject and date; and export attendance as CSV.
- **Supabase storage:** Store student and teacher profiles, subject enrollments, face/voice embeddings, and attendance logs.

## How recognition works

- **Face:** dlib creates a 128-dimensional face embedding. The application compares it with enrolled student data and uses a scikit-learn SVM as part of identification.
- **Voice:** Resemblyzer creates speaker embeddings from recorded audio. Voice registration is optional.

The app currently stores **one face embedding per student**. Recognition quality depends on the image, lighting, pose, and face size in the classroom photo. The project does not currently implement liveness detection, so face matching alone should not be treated as spoof-proof authentication. Voice recognition is also an experimental attendance option and should be checked in the intended room and recording setup.

## Technology

- Python 3.11 (the current development environment uses Python 3.11.9)
- Streamlit
- Supabase Python client and PostgreSQL
- dlib and `face_recognition_models`
- scikit-learn, NumPy, and pandas
- Resemblyzer, librosa, and WebRTC VAD wheels
- Pillow and Segno

## Project layout

```text
.
├── app.py                         # Streamlit entry point and role routing
├── requirements.txt               # Python dependencies
├── assets/                        # UI image assets
└── src/
    ├── components/                # Shared UI and dialogs
    ├── database/                  # Supabase client and database operations
    ├── pipelines/                 # Face and voice embedding/matching code
    ├── screens/                   # Home, student, teacher, and admin screens
    └── ui/                        # Shared styles and layout
```

## Requirements

- Python 3.11
- Git (required because one dependency is installed from GitHub)
- A Supabase project
- A camera and microphone for capture features; browser permission may be required

The face/audio packages include compiled and machine-learning dependencies. Python 3.11 is the version used by this project; other Python versions or operating systems may require dependency adjustments.

## Installation

1. Clone the repository and enter its folder:

   ```bash
   git clone <your-repository-url>
   cd ai-attendance-project-app
   ```

2. Create and activate a virtual environment.

   **Windows PowerShell:**

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux:**

   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   If installation fails on dlib or an audio dependency, check that Python 3.11 and a compatible package build are being used for your operating system.

## Supabase setup

The app expects these tables and relationships. Column names must match because they are referenced directly by the application.

| Table | Required columns |
|---|---|
| `students` | `student_id` (primary key), `name`, `username` (unique, nullable for older profiles), `password_hash`, `face_embedding` (JSON/JSONB), `voice_embedding` (JSON/JSONB) |
| `teachers` | `teacher_id` (primary key), `username` (unique), `password` (stores a bcrypt hash), `name` |
| `admins` | `admin_id` (primary key), `username` (unique), `password_hash`, `name`, `is_active`, `created_at` |
| `subjects` | `subject_id` (primary key), `subject_code` (unique; used as the join code), `name`, `section`, `teacher_id` (foreign key to `teachers.teacher_id`) |
| `subject_students` | `student_id` (foreign key to `students.student_id`), `subject_id` (foreign key to `subjects.subject_id`); use a composite primary key or unique constraint on both columns |
| `attendance_logs` | `id` (primary key), `timestamp` (timestamp with time zone), `subject_id` (foreign key to `subjects.subject_id`), `student_id` (foreign key to `students.student_id`), `is_present` (boolean) |

The foreign keys are important: the application uses Supabase relationships to load subject teachers, enrolled students, and attendance details. If you already created these tables, compare their columns and foreign keys with this list instead of creating duplicate tables.

### Create the first administrator

The administrator login screen does not provide a public registration form. Create an `admins` row in Supabase. Store a bcrypt hash in `password_hash`, not a plain-text password. After installing the requirements, generate a hash locally with:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'REPLACE_WITH_A_STRONG_PASSWORD'.encode(), bcrypt.gensalt()).decode())"
```

Insert the returned hash into the `admins` table along with a username and display name, and set `is_active` to `true`.

## Configure secrets

Create `.streamlit/secrets.toml` in the project folder:

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_SERVER_SIDE_SUPABASE_KEY"
```

The application reads these values in `src/database/config.py`. Use a key and Row Level Security policies appropriate for the way you deploy the app. Keep credentials in Streamlit secrets or the hosting provider's secret manager. **Never commit `.streamlit/secrets.toml`, database keys, student photos, audio recordings, or biometric embeddings to GitHub.** If a key is exposed, rotate it in Supabase.

## Run the application

From the project folder with the virtual environment activated:

```bash
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal. Open it in a browser and choose the Student, Teacher, or Administrator portal.

## Data and security notes

- Student passwords and teacher passwords are hashed with bcrypt before storage. The teacher table field is named `password`, but it contains a hash.
- Face and voice embeddings are biometric data. Restrict database access and only use data with appropriate consent and safeguards.
- The application connects to Supabase from its Python server process. Keep Supabase credentials server-side and configure database policies before exposing a deployment publicly.
- The project does not currently include liveness detection or a multi-photo face enrollment workflow.
- Face-recognition thresholds are fixed in the current code and have not been calibrated for every camera, classroom, or lighting condition.

## Contributing

Contributions and issue reports are welcome. When reporting a recognition issue, include the operating system, Python version, camera setup, and a description of the capture conditions. Do not attach identifiable student images, recordings, credentials, or embeddings.

## License

MIT License
=======
# AI-Based-Multi-Modal-Biometric-System
An AI-Based Multi-Modal Biometric System for Automated Attendance and Student Verification
>>>>>>> 7af96eae262fdb74266d8a291685b01e3a58e80e
