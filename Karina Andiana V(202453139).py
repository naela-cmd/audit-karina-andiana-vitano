# ==========================================
# APLIKASI AUDIT COBIT 5 - STREAMLIT
# PT ULTRAJAYA MILK INDUSTRY & TRADING COMPANY Tbk.
# ==========================================

import sqlite3
from datetime import datetime
import io

import pandas as pd
import plotly.express as px
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm

# ------------------------------------------
# KONFIGURASI HALAMAN
# ------------------------------------------
st.set_page_config(
    page_title="Audit COBIT 5 - PT Ultrajaya",
    page_icon="📊",
    layout="wide",
)

# ------------------------------------------
# DATA INSTRUMEN AUDIT COBIT 5
# ------------------------------------------
DOMAINS = {
    "EDM": {
        "name": "Evaluate, Direct and Monitor",
        "objective": (
            "Mengevaluasi tata kelola, pengarahan, manfaat, "
            "risiko, dan pemantauan teknologi informasi."
        ),
        "questions": [
            {
                "code": "EDM01",
                "question": "Apakah tanggung jawab dan kewenangan terkait tata kelola teknologi informasi ditetapkan dan didokumentasikan?",
            },
            {
                "code": "EDM02",
                "question": "Apakah manfaat penggunaan sistem informasi dievaluasi berdasarkan kebutuhan dan tujuan perusahaan?",
            },
            {
                "code": "EDM03",
                "question": "Apakah risiko yang berkaitan dengan penggunaan teknologi informasi diidentifikasi dan dipantau?",
            },
            {
                "code": "EDM04",
                "question": "Apakah sumber daya TI, seperti personel, perangkat, dan aplikasi, ditinjau agar sesuai dengan kebutuhan operasional?",
            },
            {
                "code": "EDM05",
                "question": "Apakah informasi mengenai kinerja, risiko, dan kendala TI dilaporkan kepada pihak yang berkepentingan?",
            },
            {
                "code": "EDM01",
                "question": "Apakah evaluasi terhadap tata kelola TI dilakukan secara berkala dan hasilnya ditindaklanjuti?",
            },
        ],
    },
    "APO": {
        "name": "Align, Plan and Organize",
        "objective": (
            "Menilai perencanaan, kebijakan, organisasi, "
            "sumber daya, risiko, dan keamanan informasi."
        ),
        "questions": [
            {
                "code": "APO01",
                "question": "Apakah kebijakan atau prosedur pengelolaan sistem informasi tersedia dan dikomunikasikan kepada pihak tersebut?",
            },
            {
                "code": "APO02",
                "question": "Apakah rencana penggunaan dan pengembangan TI diselaraskan dengan kebutuhan operasional perusahaan?",
            },
            {
                "code": "APO03",
                "question": "Apakah peluang pemanfaatan teknologi baru ditinjau berdasarkan manfaat, kebutuhan dan risiko?",
            },
            {
                "code": "APO07",
                "question": "Apakah peran, tanggung jawab, dan kompetensi personel yang mengelola atau menggunakan sistem ditetapkan?",
            },
            {
                "code": "APO12",
                "question": "Apakah risiko TI, seperti kehilangan data, kesalahan pengelolaan, atau akses tidak sah, diidentifikasi dan dinilai?",
            },
            {
                "code": "APO13",
                "question": "Apakah kebijakan keamanan informasi ditetapkan, diterapkan, dan ditinjau secara berkala?",
            },
        ],
    },
    "BAI": {
        "name": "Build, Acquire and Implement",
        "objective": (
            "Menilai kebutuhan, pengembangan atau pengadaan, "
            "perubahan, pengujian, dan penerapan sistem."
        ),
        "questions": [
            {
                "code": "BAI01",
                "question": "Apakah inisiatif perubahan atau penerapan sistem informasi direncanakan dan memiliki penanggung jawab?",
            },
            {
                "code": "BAI02",
                "question": "Apakah kebutuhan pengguna dari bagian terkait dikumpulkan dan didokumentasikan sebelum sistem dikembangkan atau diubah?",
            },
            {
                "code": "BAI03",
                "question": "Apakah solusi sistem informasi yang digunakan dievaluasi kesesuaiannya dengan kebutuhan proses bisnis?",
            },
            {
                "code": "BAI06",
                "question": "Apakah perubahan pada aplikasi, konfigurasi atau infrastruktur dicatat dan mendapat persetujuan pihak berwenang?",
            },
            {
                "code": "BAI07",
                "question": "Apakah pengujian dilakukan sebelum sistem atau perubahan sistem ditetapkan pada lingkungan operasional?",
            },
            {
                "code": "BAI10",
                "question": "Apakah inventaris komponen sistem, konfigurasi dan dokumentasi perubahan dipelihara serta diperbarui?",
            },
        ],
    },
    "DSS": {
        "name": "Deliver, Service and Support",
        "objective": (
            "Menilai operasional, penanganan insiden, "
            "keberlangsungan layanan, keamanan, dan pengendalian data."
        ),
        "questions": [
            {
                "code": "DSS01",
                "question": "Apakah operasional sistem informasi dipantau dan didukung prosedur kerja yang terdokumentasi?",
            },
            {
                "code": "DSS02",
                "question": "Apakah permintaan layanan dan gangguan sistem dicatat, diklasifikasikan, dan ditindaklanjuti hingga selesai?",
            },
            {
                "code": "DSS03",
                "question": "Apakah masalah yang berulang dianalisis untuk mengidentifikasi penyebab dan mencegah kejadian serupa?",
            },
            {
                "code": "DSS04",
                "question": "Apakah pencadangan data dan prosedur pemulihan disiapkan serta diuji sesuai kebutuhan operasional?",
            },
            {
                "code": "DSS05",
                "question": "Apakah hak akses, perlindungan perangkat, dan pemantauan kejadian keamanan diterapkan sesuai kebutuhan?",
            },
            {
                "code": "DSS06",
                "question": "Apakah pengendalian pada proses bisnis yang menggunakan sistem diterapkan untuk menjaga kelengkapan dan keakuratan data?",
            },
        ],
    },
    "MEA": {
        "name": "Monitor, Evaluate and Assess",
        "objective": (
            "Menilai pemantauan kinerja, pengendalian internal, "
            "kepatuhan, dan tindak lanjut evaluasi."
        ),
        "questions": [
            {
                "code": "MEA01",
                "question": "Apakah kinerja sistem informasi dipantau berdasarkan indikator atau target yang ditetapkan?",
            },
            {
                "code": "MEA01",
                "question": "Apakah hasil pemantauan kinerja dan gangguan sistem didokumentasikan serta dilaporkan kepada pihak terkait?",
            },
            {
                "code": "MEA02",
                "question": "Apakah pengendalian internal terhadap sistem informasi dievaluasi secara berkala?",
            },
            {
                "code": "MEA02",
                "question": "Apakah kelemahan pengendalian yang ditemukan dicatat, dinilai risikonya, dan ditindaklanjuti?",
            },
            {
                "code": "MEA03",
                "question": "Apakah penggunaan sistem informasi diperiksa kesesuaiannya dengan kebijakan internal dan ketentuan yang relevan?",
            },
            {
                "code": "MEA01",
                "question": "Apakah pelaksanaan rekomendasi hasil evaluasi atau audit dipantau sampai status tindak lanjutnya jelas?",
            },
        ],
    },
}

# ------------------------------------------
# DATABASE SQLITE
# ------------------------------------------
DB_NAME = "audit_ultrajaya.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_identity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            audit_object TEXT,
            audit_period TEXT,
            audit_date TEXT,
            auditor TEXT,
            department TEXT,
            respondent TEXT,
            respondent_position TEXT,
            system_examined TEXT,
            audit_purpose TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT,
            question_number INTEGER,
            question_code TEXT,
            question TEXT,
            answer TEXT,
            evidence TEXT,
            auditor_note TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT,
            condition TEXT,
            evidence TEXT,
            risk TEXT,
            recommendation TEXT,
            priority TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_followups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            finding TEXT,
            improvement TEXT,
            responsible_person TEXT,
            target_date TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


create_database()


# ------------------------------------------
# FUNGSI DATABASE
# ------------------------------------------
def save_identity(
    audit_period,
    audit_date,
    auditor,
    department,
    respondent,
    respondent_position,
    system_examined,
):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO audit_identity (
            company, audit_object, audit_period, audit_date,
            auditor, department, respondent, respondent_position,
            system_examined, audit_purpose, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "PT Ultrajaya Milk Industry & Trading Company Tbk.",
            "Perancangan Instrumen Audit Sistem Informasi",
            audit_period,
            audit_date,
            auditor,
            department,
            respondent,
            respondent_position,
            system_examined,
            "Mengumpulkan bukti untuk menilai tata kelola dan manajemen TI sesuai ruang lingkup.",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()
    return "Identitas audit berhasil disimpan."


def save_answer(
    domain,
    question_number,
    question_code,
    question,
    answer,
    evidence,
    auditor_note,
):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM audit_answers WHERE domain = ? AND question_number = ?",
        (domain, question_number),
    )
    cursor.execute(
        """
        INSERT INTO audit_answers (
            domain, question_number, question_code, question,
            answer, evidence, auditor_note, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            domain,
            question_number,
            question_code,
            question,
            answer,
            evidence,
            auditor_note,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()
    return "Jawaban berhasil disimpan."


def get_answers():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM audit_answers ORDER BY domain, question_number", conn
    )
    conn.close()
    return df


def get_identity():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM audit_identity ORDER BY id DESC LIMIT 1", conn
    )
    conn.close()
    return df


def save_finding(domain, condition, evidence, risk, recommendation, priority):
    if not condition.strip():
        return False, "Kondisi temuan belum diisi."
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO audit_findings (
            domain, condition, evidence, risk, recommendation, priority, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            domain,
            condition,
            evidence,
            risk,
            recommendation,
            priority,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()
    return True, "Temuan audit berhasil disimpan."


def get_findings():
    conn = get_connection()
    df = pd.read_sql_query(
        """
        SELECT
            id, domain, condition AS kondisi, evidence AS bukti,
            risk AS risiko, recommendation AS rekomendasi, priority AS prioritas
        FROM audit_findings
        ORDER BY id DESC
        """,
        conn,
    )
    conn.close()
    return df


def save_followup(finding, improvement, responsible_person, target_date, status):
    if not finding.strip() or not improvement.strip():
        return False, "Temuan dan tindakan perbaikan wajib diisi."
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO audit_followups (
            finding, improvement, responsible_person, target_date, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            finding,
            improvement,
            responsible_person,
            target_date,
            status,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()
    return True, "Rencana tindak lanjut berhasil disimpan."


def get_followups():
    conn = get_connection()
    df = pd.read_sql_query(
        """
        SELECT
            id, finding AS temuan, improvement AS tindakan_perbaikan,
            responsible_person AS penanggung_jawab, target_date AS target_waktu, status
        FROM audit_followups
        ORDER BY id DESC
        """,
        conn,
    )
    conn.close()
    return df


# ------------------------------------------
# REKAPITULASI & STATISTIK
# ------------------------------------------
def get_recap():
    df = get_answers()
    rows = []
    for domain in DOMAINS.keys():
        domain_data = df[df["domain"] == domain]
        jumlah_ya = (domain_data["answer"] == "Ya").sum()
        jumlah_tidak = (domain_data["answer"] == "Tidak").sum()
        jumlah_na = (domain_data["answer"] == "N/A").sum()
        rows.append(
            {
                "Domain": domain,
                "Jumlah Pertanyaan": 6,
                "Ya": int(jumlah_ya),
                "Tidak": int(jumlah_tidak),
                "N/A": int(jumlah_na),
                "Belum Dijawab": 6 - len(domain_data),
            }
        )
    return pd.DataFrame(rows)


def get_dashboard_stats():
    answers = get_answers()
    findings = get_findings()
    followups = get_followups()
    total_questions = 30
    answered = len(answers)
    total_yes = (answers["answer"] == "Ya").sum() if not answers.empty else 0
    total_no = (answers["answer"] == "Tidak").sum() if not answers.empty else 0
    total_na = (answers["answer"] == "N/A").sum() if not answers.empty else 0
    completion = round(answered / total_questions * 100, 1)
    return {
        "total_questions": total_questions,
        "answered": answered,
        "completion": completion,
        "yes": int(total_yes),
        "no": int(total_no),
        "na": int(total_na),
        "findings": len(findings),
        "followups": len(followups),
    }


# ------------------------------------------
# FUNGSI EKSPOR PDF (IN-MEMORY)
# ------------------------------------------
def generate_pdf_bytes():
    recap = get_recap()
    answers = get_answers()
    findings = get_findings()
    followups = get_followups()

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("LAPORAN INSTRUMEN AUDIT SISTEM INFORMASI", styles["Title"]))
    content.append(
        Paragraph(
            "COBIT 5 - PT Ultrajaya Milk Industry & Trading Company Tbk.",
            styles["Heading2"],
        )
    )
    content.append(Spacer(1, 15))
    content.append(Paragraph("1. Rekapitulasi Hasil Penilaian", styles["Heading2"]))

    recap_data = [list(recap.columns)] + recap.astype(str).values.tolist()
    recap_table = Table(recap_data, repeatRows=1)
    recap_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#176B87")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    content.append(recap_table)
    content.append(Spacer(1, 20))

    content.append(Paragraph("2. Detail Jawaban Audit", styles["Heading2"]))
    if not answers.empty:
        answer_data = [["Domain", "No.", "Kode", "Jawaban", "Bukti", "Catatan Auditor"]]
        for _, row in answers.iterrows():
            answer_data.append(
                [
                    str(row["domain"]),
                    str(row["question_number"]),
                    str(row["question_code"]),
                    str(row["answer"]),
                    str(row["evidence"] or "-")[:100],
                    str(row["auditor_note"] or "-")[:100],
                ]
            )
        answer_table = Table(
            answer_data,
            repeatRows=1,
            colWidths=[2 * cm, 1 * cm, 2 * cm, 2 * cm, 9 * cm, 9 * cm],
        )
        answer_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#176B87")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        content.append(answer_table)
    else:
        content.append(Paragraph("Belum terdapat jawaban audit.", styles["Normal"]))

    content.append(PageBreak())

    content.append(Paragraph("3. Formulir Temuan Audit", styles["Heading2"]))
    if not findings.empty:
        finding_data = [["Domain", "Kondisi", "Bukti", "Risiko", "Rekomendasi", "Prioritas"]]
        for _, row in findings.iterrows():
            finding_data.append(
                [
                    str(row["domain"]),
                    str(row["kondisi"] or "-")[:100],
                    str(row["bukti"] or "-")[:100],
                    str(row["risiko"] or "-")[:100],
                    str(row["rekomendasi"] or "-")[:100],
                    str(row["prioritas"] or "-"),
                ]
            )
        finding_table = Table(finding_data, repeatRows=1)
        finding_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#176B87")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        content.append(finding_table)
    else:
        content.append(Paragraph("Belum terdapat temuan audit.", styles["Normal"]))

    content.append(Spacer(1, 20))
    content.append(Paragraph("4. Rencana Tindak Lanjut", styles["Heading2"]))
    if not followups.empty:
        followup_data = [
            ["Temuan", "Tindakan Perbaikan", "Penanggung Jawab", "Target Waktu", "Status"]
        ]
        for _, row in followups.iterrows():
            followup_data.append(
                [
                    str(row["temuan"] or "-")[:100],
                    str(row["tindakan_perbaikan"] or "-")[:100],
                    str(row["penanggung_jawab"] or "-"),
                    str(row["target_waktu"] or "-"),
                    str(row["status"] or "-"),
                ]
            )
        followup_table = Table(followup_data, repeatRows=1)
        followup_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#176B87")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        content.append(followup_table)
    else:
        content.append(Paragraph("Belum terdapat rencana tindak lanjut.", styles["Normal"]))

    content.append(Spacer(1, 20))
    content.append(
        Paragraph(
            "Catatan: Rekapitulasi jawaban bukan penetapan capability level "
            "atau kesimpulan kondisi aktual perusahaan. Penilaian aktual "
            "memerlukan pemeriksaan dan verifikasi bukti pendukung.",
            styles["Italic"],
        )
    )

    document.build(content)
    buffer.seek(0)
    return buffer.getvalue()


# ------------------------------------------
# CUSTOM CSS (SENADA DENGAN DESAIN ASLI)
# ------------------------------------------
st.markdown(
    """
    <style>
    .header-box {
        background: linear-gradient(120deg, #102a43, #176b87);
        padding: 28px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 20px;
    }
    .header-box h1 {
        font-size: 28px;
        margin: 0 0 6px 0;
        color: white;
    }
    .header-box p {
        color: #e2edf5;
        margin: 0;
        font-size: 15px;
    }
    .stat-card {
        background: white;
        border: 1px solid #e3eaf1;
        border-radius: 13px;
        padding: 18px 20px;
        margin-bottom: 12px;
    }
    .stat-label {
        color: #64748b;
        font-size: 13px;
    }
    .stat-number {
        color: #102a43;
        font-size: 28px;
        font-weight: 700;
        margin: 6px 0;
    }
    .stat-caption {
        color: #8493a5;
        font-size: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------
# HEADER
# ------------------------------------------
st.markdown(
    """
    <div class="header-box">
        <h1>INFORMATION SYSTEM AUDIT</h1>
        <p>COBIT 5 Assessment System</p>
        <p>PT Ultrajaya Milk Industry &amp; Trading Company Tbk.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------
# TABS
# ------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    [
        "Dashboard",
        "Identitas Audit",
        "Form Audit",
        "Rekapitulasi",
        "Temuan Audit",
        "Tindak Lanjut",
        "Ekspor Laporan",
    ]
)

# TAB 1 - DASHBOARD
with tab1:
    st.subheader("Ringkasan Audit")
    stats = get_dashboard_stats()
    recap = get_recap()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Total Pertanyaan</div>
                <div class="stat-number">{stats['total_questions']}</div>
                <div class="stat-caption">Instrumen COBIT 5</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Pertanyaan Terjawab</div>
                <div class="stat-number">{stats['answered']}</div>
                <div class="stat-caption">{stats['completion']}% penyelesaian</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Jawaban Ya</div>
                <div class="stat-number">{stats['yes']}</div>
                <div class="stat-caption">Pengendalian didukung bukti</div>
            </div>""",
            unsafe_allow_html=True,
        )

    c4, c5, c6 = st.columns(3)
    with c4:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Jawaban Tidak</div>
                <div class="stat-number">{stats['no']}</div>
                <div class="stat-caption">Perlu pemeriksaan lebih lanjut</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Temuan Audit</div>
                <div class="stat-number">{stats['findings']}</div>
                <div class="stat-caption">Temuan yang dicatat</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c6:
        st.markdown(
            f"""<div class="stat-card">
                <div class="stat-label">Rencana Tindak Lanjut</div>
                <div class="stat-number">{stats['followups']}</div>
                <div class="stat-caption">Tindakan perbaikan</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.write(f"**Progres pengisian audit:** {stats['completion']}% dari 30 pertanyaan telah dijawab.")
    st.progress(min(stats["completion"] / 100.0, 1.0))

    chart = px.bar(
        recap,
        x="Domain",
        y=["Ya", "Tidak", "N/A"],
        barmode="group",
        title="Rekapitulasi Jawaban per Domain",
        labels={"value": "Jumlah jawaban", "variable": "Kategori jawaban"},
    )
    chart.update_layout(template="plotly_white", legend_title_text="Jawaban", height=400)
    st.plotly_chart(chart, use_container_width=True)

    st.write("**Rekapitulasi per Domain**")
    st.dataframe(recap, use_container_width=True, hide_index=True)

# TAB 2 - IDENTITAS AUDIT
with tab2:
    st.subheader("Formulir Identitas Audit")
    st.caption("Lengkapi informasi dasar pemeriksaan.")

    with st.form("form_identitas"):
        col1, col2 = st.columns(2)
        with col1:
            audit_period = st.text_input("Periode Audit", placeholder="Contoh: Januari 2026")
            auditor = st.text_input("Nama Auditor", value="Karina Andriana Vitano")
            respondent = st.text_input("Nama Narasumber")
        with col2:
            audit_date = st.text_input("Tanggal Audit", placeholder="Contoh: 09 November 2026")
            department = st.text_input(
                "Unit atau Bagian yang Diperiksa", value="Pengelolaan Sistem Informasi"
            )
            respondent_position = st.text_input("Jabatan Narasumber")

        system_examined = st.text_input(
            "Sistem yang Diperiksa",
            value="Pengelolaan Sistem Informasi dan Teknologi Informasi Perusahaan",
        )
        submitted_id = st.form_submit_button("Simpan Identitas Audit", type="primary")
        if submitted_id:
            msg = save_identity(
                audit_period,
                audit_date,
                auditor,
                department,
                respondent,
                respondent_position,
                system_examined,
            )
            st.success(msg)

    latest_id = get_identity()
    if not latest_id.empty:
        st.write("**Identitas Audit Terakhir Tersimpan**")
        st.dataframe(latest_id, use_container_width=True, hide_index=True)

# TAB 3 - FORM AUDIT
with tab3:
    st.subheader("Formulir Audit COBIT 5")

    domain_select = st.selectbox(
        "Pilih Domain Audit",
        options=list(DOMAINS.keys()),
        index=0,
    )
    st.info(f"**{DOMAINS[domain_select]['name']}** — {DOMAINS[domain_select]['objective']}")

    question_choices = [
        f"{i+1}. {q['code']} - {q['question']}"
        for i, q in enumerate(DOMAINS[domain_select]["questions"])
    ]
    selected_question = st.selectbox("Pilih Pertanyaan Audit", options=question_choices)

    with st.form("form_jawaban"):
        answer_select = st.radio(
            "Jawaban",
            options=["Ya", "Tidak", "N/A"],
            horizontal=True,
            index=None,
        )
        evidence_input = st.text_area(
            "Bukti Pendukung",
            placeholder="Tuliskan bukti yang diperiksa, misalnya SOP, dokumen, atau catatan sistem.",
            height=90,
        )
        auditor_note_input = st.text_area(
            "Catatan Auditor",
            placeholder="Masukkan catatan pemeriksaan.",
            height=90,
        )
        submitted_ans = st.form_submit_button("Simpan Jawaban", type="primary")
        if submitted_ans:
            if not answer_select:
                st.warning("Pilih jawaban Ya, Tidak, atau N/A.")
            else:
                question_number = int(selected_question.split(".")[0])
                question_data = DOMAINS[domain_select]["questions"][question_number - 1]
                msg = save_answer(
                    domain_select,
                    question_number,
                    question_data["code"],
                    question_data["question"],
                    answer_select,
                    evidence_input,
                    auditor_note_input,
                )
                st.success(msg)

    st.markdown(
        """
        **Petunjuk pengisian:**
        - **Ya**: pengendalian tersedia dan penerapannya didukung bukti.
        - **Tidak**: pengendalian tidak tersedia atau tidak diterapkan berdasarkan pemeriksaan.
        - **N/A**: pertanyaan tidak relevan dengan ruang lingkup pemeriksaan.
        """
    )

# TAB 4 - REKAPITULASI
with tab4:
    st.subheader("Rekapitulasi Hasil Penilaian")
    st.write("**Rekapitulasi Jawaban**")
    st.dataframe(get_recap(), use_container_width=True, hide_index=True)

    st.write("**Detail Jawaban Audit**")
    st.dataframe(get_answers(), use_container_width=True, hide_index=True)

# TAB 5 - TEMUAN AUDIT
with tab5:
    st.subheader("Formulir Temuan Audit")

    with st.form("form_temuan"):
        finding_domain = st.selectbox("Domain", options=list(DOMAINS.keys()), index=0)
        finding_condition = st.text_area("Kondisi Temuan", height=80)
        finding_evidence = st.text_area("Bukti Pendukung", height=80)
        finding_risk = st.text_area("Risiko", height=80)
        finding_recommendation = st.text_area("Rekomendasi", height=80)
        finding_priority = st.radio(
            "Prioritas", options=["Tinggi", "Sedang", "Rendah"], horizontal=True
        )
        submitted_find = st.form_submit_button("Simpan Temuan", type="primary")
        if submitted_find:
            ok, msg = save_finding(
                finding_domain,
                finding_condition,
                finding_evidence,
                finding_risk,
                finding_recommendation,
                finding_priority,
            )
            if ok:
                st.success(msg)
            else:
                st.warning(msg)

    st.write("**Daftar Temuan Audit**")
    st.dataframe(get_findings(), use_container_width=True, hide_index=True)

# TAB 6 - TINDAK LANJUT
with tab6:
    st.subheader("Rencana Tindak Lanjut Audit")

    with st.form("form_tindak_lanjut"):
        followup_finding = st.text_area("Temuan yang Diperbaiki", height=70)
        followup_improvement = st.text_area("Tindakan Perbaikan", height=80)
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            followup_responsible = st.text_input("Penanggung Jawab")
        with col_f2:
            followup_target = st.text_input(
                "Target Waktu", placeholder="Contoh: 30 November 2026"
            )
        with col_f3:
            followup_status_input = st.selectbox(
                "Status Tindakan",
                options=["Belum dimulai", "Sedang berjalan", "Selesai"],
            )
        submitted_fu = st.form_submit_button("Simpan Tindak Lanjut", type="primary")
        if submitted_fu:
            ok, msg = save_followup(
                followup_finding,
                followup_improvement,
                followup_responsible,
                followup_target,
                followup_status_input,
            )
            if ok:
                st.success(msg)
            else:
                st.warning(msg)

    st.write("**Daftar Rencana Tindak Lanjut**")
    st.dataframe(get_followups(), use_container_width=True, hide_index=True)

# TAB 7 - EKSPOR LAPORAN
with tab7:
    st.subheader("Ekspor Hasil Audit")
    st.caption("Unduh rekapitulasi dan dokumentasi hasil pengisian audit.")

    col_e1, col_e2, col_e3 = st.columns(3)
    with col_e1:
        recap_csv = get_recap().to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Unduh Rekapitulasi CSV",
            data=recap_csv,
            file_name="rekap_audit_ultrajaya.csv",
            mime="text/csv",
            type="primary",
        )
    with col_e2:
        detail_csv = get_answers().to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Unduh Detail Jawaban CSV",
            data=detail_csv,
            file_name="detail_jawaban_ultrajaya.csv",
            mime="text/csv",
        )
    with col_e3:
        pdf_bytes = generate_pdf_bytes()
        st.download_button(
            label="📄 Unduh Laporan PDF",
            data=pdf_bytes,
            file_name="laporan_audit_ultrajaya.pdf",
            mime="application/pdf",
            type="primary",
        )