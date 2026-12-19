-- ============================================================================
-- Query native Metabase (PostgreSQL) untuk dashboard "Student Retention Monitoring"
-- Tabel: students (dari data/students_dashboard.csv), enrolled_risk (data/enrolled_risk_scores.csv)
--
-- FILTER: pada setiap kartu bertanda [FILTER], tulis klausa WHERE seperti contoh, lalu pada panel
-- variabel di kanan atas editor SQL ubah:
--   course_name -> Variable type: Field Filter, Field to map to: Students > Course Name
--   attendance  -> Variable type: Field Filter, Field to map to: Students > Attendance
-- Lalu pada dashboard klik "Add a filter" -> Text or Category -> hubungkan ke kartu-kartu tersebut.
-- ============================================================================

-- K1. Total siswa (KPI, Number)
SELECT COUNT(*) AS "Total Siswa" FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]];

-- K2-K4. KPI per status. Buat 3 kartu Number, ganti 'Dropout' menjadi 'Enrolled' / 'Graduate'
SELECT COUNT(*) AS "Jumlah Dropout" FROM students
WHERE status = 'Dropout' [[AND {{course_name}}]] [[AND {{attendance}}]];

-- K5. Proporsi siswa per status (KPI tabel kecil / Bar) - jumlah DAN persentase
SELECT status AS "Status", COUNT(*) AS "Jumlah Siswa",
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS "Persentase (%)"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY status ORDER BY 2 DESC;

-- C1. Proporsi dropout per program studi (SEMUA 17 prodi, Bar horizontal, tanpa "Other") [FILTER attendance]
SELECT course_name AS "Program Studi", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{attendance}}]]
GROUP BY course_name ORDER BY 2 DESC;

-- C2. Proporsi dropout per status pembayaran biaya kuliah (Bar) [FILTER]
SELECT tuition_status AS "Status Pembayaran", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY tuition_status ORDER BY 2 DESC;

-- C3. Proporsi dropout: debitur vs bukan debitur (Bar) [FILTER]
SELECT debtor AS "Status Debitur", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY debtor ORDER BY 2 DESC;

-- C4. Proporsi dropout: penerima beasiswa vs tidak (Bar) [FILTER]
SELECT scholarship AS "Beasiswa", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY scholarship ORDER BY 2 DESC;

-- C5. Proporsi dropout per kelompok usia saat mendaftar (Bar vertikal) [FILTER]
SELECT age_group AS "Kelompok Usia", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY age_group ORDER BY MIN(age_at_enrollment);

-- C6. Proporsi dropout per gender (Bar) [FILTER]
SELECT gender AS "Gender", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY gender ORDER BY 2 DESC;

-- C7. Proporsi dropout per jalur pendaftaran (kategori n >= 30, Bar horizontal) [FILTER]
SELECT application_mode AS "Jalur Pendaftaran", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY application_mode HAVING COUNT(*) >= 30 ORDER BY 2 DESC;

-- A1. Performa akademik: rata-rata unit lulus per status (Bar berkelompok) [FILTER]
SELECT status AS "Status",
       ROUND(AVG(units_approved_sem1)::numeric, 2) AS "Rata-rata Unit Lulus Semester 1",
       ROUND(AVG(units_approved_sem2)::numeric, 2) AS "Rata-rata Unit Lulus Semester 2"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY status ORDER BY status;

-- A2. Performa akademik: rata-rata rasio kelulusan (NULL diabaikan otomatis oleh AVG) (Bar) [FILTER]
SELECT status AS "Status",
       ROUND((100 * AVG(approval_ratio_sem1))::numeric, 1) AS "Rasio Lulus Semester 1 (%)",
       ROUND((100 * AVG(approval_ratio_sem2))::numeric, 1) AS "Rasio Lulus Semester 2 (%)"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY status ORDER BY status;

-- A3. Performa akademik: rata-rata nilai per status (Bar) [FILTER]
SELECT status AS "Status",
       ROUND(AVG(avg_grade_sem1)::numeric, 2) AS "Nilai Rata-rata Semester 1",
       ROUND(AVG(avg_grade_sem2)::numeric, 2) AS "Nilai Rata-rata Semester 2"
FROM students WHERE 1=1 [[AND {{course_name}}]] [[AND {{attendance}}]]
GROUP BY status ORDER BY status;

-- A4. Proporsi dropout per waktu kuliah (Bar)
SELECT attendance AS "Waktu Kuliah", ROUND(100.0 * AVG(is_dropout), 2) AS "Proporsi Dropout (%)",
       COUNT(*) AS "Jumlah Siswa"
FROM students WHERE 1=1 [[AND {{course_name}}]]
GROUP BY attendance;

-- R1. Siswa Enrolled per tingkat risiko dropout (Bar / Pie) - hasil model
SELECT risk_tier AS "Tingkat Risiko", COUNT(*) AS "Jumlah Siswa"
FROM enrolled_risk GROUP BY risk_tier
ORDER BY CASE risk_tier WHEN 'Tinggi' THEN 1 WHEN 'Waspada' THEN 2 ELSE 3 END;

-- R2. 10 siswa Enrolled berisiko tertinggi (Table, pelengkap)
SELECT student_id AS "ID Siswa", course_name AS "Program Studi",
       ROUND((100 * dropout_probability)::numeric, 1) AS "Probabilitas Dropout (%)", risk_tier AS "Tingkat Risiko"
FROM enrolled_risk ORDER BY dropout_probability DESC LIMIT 10;
