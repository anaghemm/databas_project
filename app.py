from flask import Flask, render_template_string, request, redirect, url_for, flash, get_flashed_messages
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = "primary_care_secret_key"


# ─────────────────────────────────────────
# Database connection
# ─────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Anaghem123"),
        database=os.getenv("DB_NAME", "primary_care_db")
    )


# ─────────────────────────────────────────
# Shared styles
# ─────────────────────────────────────────
BASE_STYLE = """
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --navy: #0d1b3e; --teal: #0a7c6e; --teal-lt: #0fb39e;
    --sky: #e8f4f2; --white: #ffffff; --slate: #64748b;
    --muted: #94a3b8; --border: #e2e8f0;
    --warn: #f59e0b; --ok: #22c55e;
    --shadow: 0 1px 3px rgba(0,0,0,.06), 0 4px 16px rgba(0,0,0,.06);
    --radius: 12px;
  }
  html, body { height: 100%; }
  body { font-family: 'Sora', sans-serif; background: #f0f4f8; color: var(--navy); display: flex; min-height: 100vh; }

  /* Sidebar */
  .sidebar { width: 240px; min-height: 100vh; background: var(--navy); display: flex; flex-direction: column; padding: 28px 0 20px; position: fixed; top: 0; left: 0; bottom: 0; z-index: 100; }
  .sidebar-logo { display: flex; align-items: center; gap: 10px; padding: 0 24px 32px; border-bottom: 1px solid rgba(255,255,255,.08); margin-bottom: 16px; }
  .sidebar-logo .icon { width: 36px; height: 36px; background: var(--teal); border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 18px; }
  .sidebar-logo span { font-size: 15px; font-weight: 700; color: var(--white); line-height: 1.2; }
  .sidebar-logo small { display: block; font-size: 10px; font-weight: 400; color: var(--muted); letter-spacing: .08em; text-transform: uppercase; }
  .nav-item { display: flex; align-items: center; gap: 12px; padding: 11px 24px; color: rgba(255,255,255,.55); text-decoration: none; font-size: 13.5px; font-weight: 500; border-left: 3px solid transparent; transition: all .18s; }
  .nav-item:hover, .nav-item.active { color: var(--white); background: rgba(255,255,255,.06); border-left-color: var(--teal-lt); }
  .nav-item .ni { font-size: 16px; }

  /* Layout */
  .main { margin-left: 240px; flex: 1; padding: 36px 40px; min-height: 100vh; }
  .page-header { margin-bottom: 32px; }
  .page-header h1 { font-size: 24px; font-weight: 700; color: var(--navy); letter-spacing: -.02em; }
  .page-header p { color: var(--slate); font-size: 13.5px; margin-top: 4px; }

  /* Stat cards */
  .stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 32px; }
  .stat-card { background: var(--white); border-radius: var(--radius); padding: 20px 22px; box-shadow: var(--shadow); border-top: 3px solid var(--teal); display: flex; flex-direction: column; gap: 6px; transition: transform .18s; }
  .stat-card:hover { transform: translateY(-2px); }
  .stat-card.warn { border-top-color: var(--warn); }
  .stat-card.ok   { border-top-color: var(--ok); }
  .stat-card.info { border-top-color: #6366f1; }
  .stat-card .label { font-size: 11px; text-transform: uppercase; letter-spacing: .1em; color: var(--muted); font-weight: 600; }
  .stat-card .value { font-size: 34px; font-weight: 700; color: var(--navy); letter-spacing: -.03em; line-height: 1; }

  /* Cards */
  .card { background: var(--white); border-radius: var(--radius); box-shadow: var(--shadow); overflow: hidden; margin-bottom: 24px; }
  .card-header { padding: 16px 22px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; }
  .card-header h2 { font-size: 14px; font-weight: 700; color: var(--navy); }
  .card-body { padding: 0; }

  /* Tables */
  table { width: 100%; border-collapse: collapse; }
  thead th { background: #f8fafc; padding: 11px 18px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); text-align: left; border-bottom: 1px solid var(--border); }
  tbody tr { border-bottom: 1px solid var(--border); transition: background .12s; }
  tbody tr:last-child { border-bottom: none; }
  tbody tr:hover { background: #fafbfc; }
  td { padding: 13px 18px; font-size: 13.5px; color: var(--navy); }
  td.muted { color: var(--slate); }
  td.mono { font-family: 'DM Mono', monospace; font-size: 12px; color: var(--slate); }

  /* Badges */
  .badge { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 600; letter-spacing: .03em; }
  .badge-green  { background: #dcfce7; color: #166534; }
  .badge-yellow { background: #fef9c3; color: #854d0e; }
  .badge-blue   { background: #dbeafe; color: #1d4ed8; }
  .badge-gray   { background: #f1f5f9; color: var(--slate); }
  .badge-red    { background: #fee2e2; color: #991b1b; }

  /* Buttons */
  .btn-link { display: inline-block; padding: 6px 14px; background: var(--sky); color: var(--teal); border-radius: 8px; font-size: 12.5px; font-weight: 600; text-decoration: none; transition: background .15s, color .15s; }
  .btn-link:hover { background: var(--teal); color: var(--white); }
  .btn-primary { display: inline-block; padding: 10px 22px; background: var(--teal); color: var(--white); border: none; border-radius: 9px; font-size: 13.5px; font-weight: 600; font-family: inherit; cursor: pointer; transition: background .15s; }
  .btn-primary:hover { background: var(--teal-lt); }

  /* Detail layout */
  .detail-grid { display: grid; grid-template-columns: 300px 1fr; gap: 24px; align-items: start; }
  .info-list { padding: 20px 22px; }
  .info-row { display: flex; flex-direction: column; margin-bottom: 16px; }
  .info-row:last-child { margin-bottom: 0; }
  .info-row .key { font-size: 10.5px; text-transform: uppercase; letter-spacing: .1em; color: var(--muted); font-weight: 700; margin-bottom: 4px; }
  .info-row .val { font-size: 14px; font-weight: 500; color: var(--navy); }

  /* Avatar */
  .avatar { width: 56px; height: 56px; border-radius: 14px; background: linear-gradient(135deg, var(--teal) 0%, var(--teal-lt) 100%); color: white; display: inline-flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 700; flex-shrink: 0; }
  .patient-name-row { display: flex; align-items: center; gap: 16px; margin-bottom: 28px; }
  .patient-name-row h1 { font-size: 22px; font-weight: 700; }

  /* Stats bars */
  .stat-list { padding: 4px 0; }
  .stat-row { display: flex; align-items: center; justify-content: space-between; padding: 14px 22px; border-bottom: 1px solid var(--border); }
  .stat-row:last-child { border-bottom: none; }
  .stat-row .name { font-size: 13.5px; font-weight: 500; }
  .stat-row .sub  { font-size: 11.5px; color: var(--slate); margin-top: 2px; }
  .stat-row .count { font-size: 20px; font-weight: 700; color: var(--teal); }
  .bar-wrap { flex: 1; margin: 0 20px; height: 6px; background: var(--border); border-radius: 99px; overflow: hidden; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, var(--teal), var(--teal-lt)); border-radius: 99px; }

  /* Forms */
  .form-wrap { max-width: 680px; }
  .form-grid  { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .form-group { display: flex; flex-direction: column; gap: 6px; margin-bottom: 16px; }
  .form-group label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); }
  .form-group input, .form-group select, .form-group textarea { border: 1px solid var(--border); border-radius: 8px; padding: 9px 13px; font-size: 13.5px; font-family: inherit; color: var(--navy); background: #fafbfc; transition: border-color .15s; }
  .form-group input:focus, .form-group select:focus, .form-group textarea:focus { outline: none; border-color: var(--teal); box-shadow: 0 0 0 3px rgba(10,124,110,.12); }
  .form-group textarea { resize: vertical; min-height: 80px; }
  .form-span2 { grid-column: span 2; }

  /* Flash */
  .flash { padding: 12px 18px; border-radius: 9px; font-size: 13px; font-weight: 600; margin-bottom: 20px; background: #dcfce7; color: #166534; }
</style>
"""

NAV = """
<nav class="sidebar">
  <div class="sidebar-logo">
    <div class="icon">&#127973;</div>
    <div><span>PrimaryCare<br><small>Dashboard</small></span></div>
  </div>
  <a href="/"          class="nav-item {% if active=='home'      %}active{% endif %}"><span class="ni">&#128202;</span> &Ouml;versikt</a>
  <a href="/patients"  class="nav-item {% if active=='patients'  %}active{% endif %}"><span class="ni">&#128100;</span> Patienter</a>
  <a href="/journals"  class="nav-item {% if active=='journals'  %}active{% endif %}"><span class="ni">&#128221;</span> Journaler</a>
  <a href="/labtests"  class="nav-item {% if active=='labtests'  %}active{% endif %}"><span class="ni">&#129514;</span> Labbtester</a>
  <a href="/referrals" class="nav-item {% if active=='referrals' %}active{% endif %}"><span class="ni">&#128203;</span> Remisser</a>
  <a href="/stats"     class="nav-item {% if active=='stats'     %}active{% endif %}"><span class="ni">&#128200;</span> Statistik</a>
</nav>
"""


def badge(status):
    m = {
        "Registered":  ("badge-blue",   status),
        "Completed":   ("badge-green",  status),
        "Pending":     ("badge-yellow", status),
        "Accepted":    ("badge-green",  status),
        "Rejected":    ("badge-red",    status),
        "In Progress": ("badge-yellow", status),
        "Ordered":     ("badge-blue",   status),
        "No-show":     ("badge-gray",   status),
    }
    cls, label = m.get(status, ("badge-gray", status))
    return f'<span class="badge {cls}">{label}</span>'


def flash_html():
    msgs = get_flashed_messages()
    return "".join(f'<div class="flash">&#10003; {m}</div>' for m in msgs)


# ═══════════════════════════════════════════════════════
# HOME
# ═══════════════════════════════════════════════════════
@app.route("/")
def index():
    db = get_db(); cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS n FROM Patient")
    n_patients = cur.fetchone()["n"]

    cur.execute("SELECT COUNT(*) AS n FROM Visit")
    n_visits = cur.fetchone()["n"]

    cur.execute("SELECT COUNT(*) AS n FROM Lab_Test WHERE Status != 'Completed'")
    n_pending_labs = cur.fetchone()["n"]

    cur.execute("SELECT COUNT(*) AS n FROM Referral WHERE Status = 'Pending'")
    n_pending_ref = cur.fetchone()["n"]

    # Multi-table JOIN: Visit + Patient + Doctor
    cur.execute("""
        SELECT v.Visit_Date, v.Visit_Time, v.Reason, v.Status,
               p.First_Name AS PF, p.Last_Name AS PL,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Visit v
        JOIN Patient p ON v.Patient_ID = p.Patient_ID
        JOIN Doctor  d ON v.Doctor_ID  = d.Doctor_ID
        ORDER BY v.Visit_Date DESC, v.Visit_Time DESC
        LIMIT 8
    """)
    recent = cur.fetchall()
    cur.close(); db.close()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Oversikt</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header"><h1>Oversikt</h1><p>Sammanfattning av kliniken.</p></div>
      <div class="stats-grid">
        <div class="stat-card"><div class="label">Patienter</div><div class="value">{{ np }}</div></div>
        <div class="stat-card ok"><div class="label">Registrerade besok</div><div class="value">{{ nv }}</div></div>
        <div class="stat-card warn"><div class="label">Aktiva labbtester</div><div class="value">{{ nl }}</div></div>
        <div class="stat-card info"><div class="label">Oppen remisser</div><div class="value">{{ nr }}</div></div>
      </div>
      <div class="card">
        <div class="card-header"><h2>Senaste besok</h2><a href="/patients" class="btn-link">Alla patienter &rarr;</a></div>
        <div class="card-body">
          <table>
            <thead><tr><th>Patient</th><th>Datum</th><th>Anledning</th><th>Lakare</th><th>Status</th></tr></thead>
            <tbody>
            {% for v in recent %}
              <tr>
                <td><strong>{{ v.PF }} {{ v.PL }}</strong></td>
                <td class="mono">{{ v.Visit_Date }}</td>
                <td class="muted">{{ v.Reason }}</td>
                <td>Dr. {{ v.DF }} {{ v.DL }}</td>
                <td>{{ badge(v.Status)|safe }}</td>
              </tr>
            {% endfor %}
            </tbody>
          </table>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, np=n_patients, nv=n_visits,
         nl=n_pending_labs, nr=n_pending_ref, recent=recent,
         badge=badge, active="home")


# ═══════════════════════════════════════════════════════
# PATIENTS LIST
# ═══════════════════════════════════════════════════════
@app.route("/patients")
def patients():
    db = get_db(); cur = db.cursor(dictionary=True)
    # Aggregation + GROUP BY + GetPatientAge function
    cur.execute("""
        SELECT p.*,
               GetPatientAge(p.Date_of_Birth)  AS Age,
               COUNT(DISTINCT v.Visit_ID)       AS Visit_Count
        FROM Patient p
        LEFT JOIN Visit v ON p.Patient_ID = v.Patient_ID
        GROUP BY p.Patient_ID
        ORDER BY p.Last_Name, p.First_Name
    """)
    rows = cur.fetchall()
    cur.close(); db.close()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Patienter</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header" style="display:flex;align-items:center;justify-content:space-between;margin-bottom:32px;">
        <div><h1>Patienter</h1><p>{{ rows|length }} registrerade.</p></div>
        <a href="/patients/new" class="btn-primary" style="text-decoration:none;">+ Ny patient</a>
      </div>
      <div class="card"><div class="card-body">
        <table>
          <thead><tr><th>#</th><th>Namn</th><th>Alder</th><th>Telefon</th><th>Besok</th><th></th></tr></thead>
          <tbody>
          {% for p in rows %}
          <tr>
            <td class="mono">{{ p.Patient_ID }}</td>
            <td><strong>{{ p.First_Name }} {{ p.Last_Name }}</strong></td>
            <td class="muted">{{ p.Age }} ar</td>
            <td class="mono">{{ p.Phone }}</td>
            <td><span class="badge badge-blue">{{ p.Visit_Count }}</span></td>
            <td><a href="/patients/{{ p.Patient_ID }}" class="btn-link">Oppna &rarr;</a></td>
          </tr>
          {% endfor %}
          </tbody>
        </table>
      </div></div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, rows=rows, active="patients")


# ═══════════════════════════════════════════════════════
# PATIENT DETAIL
# ═══════════════════════════════════════════════════════
@app.route("/patients/<int:pid>")
def patient_detail(pid):
    db = get_db(); cur = db.cursor(dictionary=True)

    cur.execute("SELECT *, GetPatientAge(Date_of_Birth) AS Age FROM Patient WHERE Patient_ID=%s", (pid,))
    pat = cur.fetchone()
    if not pat:
        cur.close(); db.close(); return "Patient hittades inte.", 404

    cur.execute("""
        SELECT v.Visit_ID, v.Visit_Date, v.Reason, v.Status,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Visit v JOIN Doctor d ON v.Doctor_ID=d.Doctor_ID
        WHERE v.Patient_ID=%s ORDER BY v.Visit_Date DESC
    """, (pid,))
    visits = cur.fetchall()

    # Query 1 – 3-way JOIN: Journal_Entry + Visit + Doctor
    cur.execute("""
        SELECT j.Entry_ID, j.Entry_Date, j.Diagnosis, j.Treatment_Plan,
               d.First_Name AS DF, d.Last_Name AS DL, v.Reason AS VR
        FROM Journal_Entry j
        JOIN Doctor d ON j.Doctor_ID=d.Doctor_ID
        JOIN Visit  v ON j.Visit_ID =v.Visit_ID
        WHERE j.Patient_ID=%s ORDER BY j.Entry_Date DESC
    """, (pid,))
    journals = cur.fetchall()

    cur.execute("""
        SELECT lt.Test_ID, lt.Test_Name, lt.Test_Date, lt.Result, lt.Status,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Lab_Test lt JOIN Doctor d ON lt.Doctor_ID=d.Doctor_ID
        WHERE lt.Patient_ID=%s ORDER BY lt.Test_Date DESC
    """, (pid,))
    labs = cur.fetchall()

    cur.execute("""
        SELECT pr.Prescription_Date, pr.Drug_Name, pr.Dosage, pr.Duration,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Prescription pr JOIN Doctor d ON pr.Doctor_ID=d.Doctor_ID
        WHERE pr.Patient_ID=%s ORDER BY pr.Prescription_Date DESC
    """, (pid,))
    prescriptions = cur.fetchall()

    cur.execute("""
        SELECT r.Referral_ID, r.Referral_Date, r.Referred_To, r.Reason, r.Status,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Referral r JOIN Doctor d ON r.Doctor_ID=d.Doctor_ID
        WHERE r.Patient_ID=%s ORDER BY r.Referral_Date DESC
    """, (pid,))
    referrals = cur.fetchall()

    cur.close(); db.close()
    initials = (pat["First_Name"][0] + pat["Last_Name"][0]).upper()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>{{ pat.First_Name }} {{ pat.Last_Name }}</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header"><a href="/patients" class="btn-link">&larr; Tillbaka</a></div>
      <div class="patient-name-row">
        <div class="avatar">{{ initials }}</div>
        <div>
          <h1>{{ pat.First_Name }} {{ pat.Last_Name }}</h1>
          <p style="color:var(--slate);font-size:13px;margin-top:4px;">ID #{{ pat.Patient_ID }} &middot; {{ pat.Age }} ar</p>
        </div>
      </div>

      <div class="detail-grid">
        <div>
          <div class="card">
            <div class="card-header"><h2>Personuppgifter</h2></div>
            <div class="info-list">
              <div class="info-row"><span class="key">Telefon</span><span class="val">{{ pat.Phone }}</span></div>
              <div class="info-row"><span class="key">E-post</span><span class="val">{{ pat.Email }}</span></div>
              <div class="info-row"><span class="key">Adress</span><span class="val">{{ pat.Address }}</span></div>
              <div class="info-row"><span class="key">Nodkontakt</span><span class="val">{{ pat.Emergency_Contact }}</span></div>
            </div>
          </div>
        </div>

        <div>
          <!-- Besok -->
          <div class="card" style="margin-bottom:24px;">
            <div class="card-header">
              <h2>Besokshistorik</h2>
              <a href="/patients/{{ pat.Patient_ID }}/add-visit" class="btn-link">+ Registrera besok</a>
            </div>
            <div class="card-body"><table>
              <thead><tr><th>Datum</th><th>Anledning</th><th>Lakare</th><th>Status</th></tr></thead>
              <tbody>
              {% for v in visits %}
                <tr>
                  <td class="mono">{{ v.Visit_Date }}</td>
                  <td class="muted">{{ v.Reason }}</td>
                  <td>Dr. {{ v.DF }} {{ v.DL }}</td>
                  <td>{{ badge(v.Status)|safe }}</td>
                </tr>
              {% endfor %}
              </tbody>
            </table></div>
          </div>

          <!-- Journaler -->
          <div class="card" style="margin-bottom:24px;">
            <div class="card-header">
              <h2>Journalanteckningar</h2>
              <span class="badge badge-blue">{{ journals|length }} st</span>
            </div>
            <div class="card-body"><table>
              <thead><tr><th>Datum</th><th>Besoksorsak</th><th>Diagnos</th><th>Behandlingsplan</th><th>Lakare</th><th></th></tr></thead>
              <tbody>
              {% for j in journals %}
                <tr>
                  <td class="mono">{{ j.Entry_Date }}</td>
                  <td class="muted">{{ j.VR }}</td>
                  <td><strong>{{ j.Diagnosis or "-" }}</strong></td>
                  <td class="muted">{{ j.Treatment_Plan or "-" }}</td>
                  <td>Dr. {{ j.DF }} {{ j.DL }}</td>
                  <td><a href="/journals/{{ j.Entry_ID }}/edit" class="btn-link">Redigera</a></td>
                </tr>
              {% endfor %}
              </tbody>
            </table></div>
          </div>

          <!-- Labbtester -->
          <div class="card" style="margin-bottom:24px;">
            <div class="card-header">
              <h2>Labbtester</h2>
              <span class="badge badge-blue">{{ labs|length }} st</span>
            </div>
            <div class="card-body"><table>
              <thead><tr><th>Datum</th><th>Test</th><th>Resultat</th><th>Lakare</th><th>Status</th><th></th></tr></thead>
              <tbody>
              {% for lt in labs %}
                <tr>
                  <td class="mono">{{ lt.Test_Date }}</td>
                  <td><strong>{{ lt.Test_Name }}</strong></td>
                  <td class="muted">{{ lt.Result or "-" }}</td>
                  <td>Dr. {{ lt.DF }} {{ lt.DL }}</td>
                  <td>{{ badge(lt.Status)|safe }}</td>
                  <td>{% if lt.Status != 'Completed' %}<a href="/labtests/{{ lt.Test_ID }}/update" class="btn-link">Uppdatera</a>{% endif %}</td>
                </tr>
              {% endfor %}
              </tbody>
            </table></div>
          </div>

          <!-- Recept -->
          <div class="card" style="margin-bottom:24px;">
            <div class="card-header">
              <h2>Recept</h2>
              <a href="/patients/{{ pat.Patient_ID }}/add-prescription" class="btn-link">+ Nytt recept</a>
            </div>
            <div class="card-body"><table>
              <thead><tr><th>Datum</th><th>Lakemedel</th><th>Dosering</th><th>Varaktighet</th><th>Lakare</th></tr></thead>
              <tbody>
              {% for pr in prescriptions %}
                <tr>
                  <td class="mono">{{ pr.Prescription_Date }}</td>
                  <td><strong>{{ pr.Drug_Name }}</strong></td>
                  <td class="muted">{{ pr.Dosage }}</td>
                  <td class="muted">{{ pr.Duration }}</td>
                  <td>Dr. {{ pr.DF }} {{ pr.DL }}</td>
                </tr>
              {% endfor %}
              </tbody>
            </table></div>
          </div>

          <!-- Remisser -->
          <div class="card">
            <div class="card-header">
              <h2>Remisser</h2>
              <span class="badge badge-blue">{{ referrals|length }} st</span>
            </div>
            <div class="card-body"><table>
              <thead><tr><th>Datum</th><th>Remitterad till</th><th>Anledning</th><th>Lakare</th><th>Status</th></tr></thead>
              <tbody>
              {% for r in referrals %}
                <tr>
                  <td class="mono">{{ r.Referral_Date }}</td>
                  <td><strong>{{ r.Referred_To }}</strong></td>
                  <td class="muted">{{ r.Reason }}</td>
                  <td>Dr. {{ r.DF }} {{ r.DL }}</td>
                  <td>{{ badge(r.Status)|safe }}</td>
                </tr>
              {% endfor %}
              </tbody>
            </table></div>
          </div>

        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, pat=pat, initials=initials,
         visits=visits, journals=journals, labs=labs,
         prescriptions=prescriptions, referrals=referrals,
         badge=badge, active="patients")


# ═══════════════════════════════════════════════════════
# ADD VISIT  →  fires trigger create_journal_on_visit
# ═══════════════════════════════════════════════════════
@app.route("/patients/<int:pid>/add-visit", methods=["GET", "POST"])
def add_visit(pid):
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM Patient WHERE Patient_ID=%s", (pid,))
    pat = cur.fetchone()
    if not pat:
        cur.close(); db.close(); return "Patient hittades inte.", 404

    cur.execute("SELECT Doctor_ID, First_Name, Last_Name FROM Doctor ORDER BY Last_Name")
    doctors = cur.fetchall()
    cur.execute("SELECT Nurse_ID, First_Name, Last_Name FROM Nurse ORDER BY Last_Name")
    nurses = cur.fetchall()

    if request.method == "POST":
        v_date    = request.form.get("visit_date", "").strip()
        v_time    = request.form.get("visit_time", "").strip()
        reason    = request.form.get("reason", "").strip()
        doctor_id = request.form.get("doctor_id", "").strip()
        nurse_id  = request.form.get("nurse_id") or None
        status    = request.form.get("status", "Registered")
        if v_date and v_time and reason and doctor_id:
            # INSERT triggers create_journal_on_visit automatically
            cur.execute("""
                INSERT INTO Visit (Visit_Date, Visit_Time, Reason, Status,
                                   Patient_ID, Doctor_ID, Nurse_ID)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (v_date, v_time, reason, status, pid, int(doctor_id), nurse_id))
            db.commit()
            cur.close(); db.close()
            flash("Besok registrerat. Journalanteckning skapad automatiskt av trigger.")
            return redirect(url_for("patient_detail", pid=pid))

    cur.close(); db.close()
    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Registrera besok</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <a href="/patients/{{ pat.Patient_ID }}" class="btn-link">&larr; Tillbaka</a>
        <h1 style="margin-top:16px;">Registrera besok</h1>
        <p>Patient: <strong>{{ pat.First_Name }} {{ pat.Last_Name }}</strong></p>
      </div>
      <div class="card form-wrap">
        <div class="card-header"><h2>Nytt besok (aktiverar trigger)</h2></div>
        <div style="padding:24px;">
          <form method="POST">
            <div class="form-grid">
              <div class="form-group"><label>Datum *</label><input type="date" name="visit_date" required></div>
              <div class="form-group"><label>Tid *</label><input type="time" name="visit_time" required></div>
              <div class="form-group form-span2"><label>Anledning *</label><input type="text" name="reason" placeholder="T.ex. Aterbesok, blodtryckskontroll" required></div>
              <div class="form-group">
                <label>Lakare *</label>
                <select name="doctor_id" required>
                  <option value="">Valj...</option>
                  {% for d in doctors %}<option value="{{ d.Doctor_ID }}">Dr. {{ d.First_Name }} {{ d.Last_Name }}</option>{% endfor %}
                </select>
              </div>
              <div class="form-group">
                <label>Sjukskoterska</label>
                <select name="nurse_id">
                  <option value="">Ingen</option>
                  {% for nu in nurses %}<option value="{{ nu.Nurse_ID }}">{{ nu.First_Name }} {{ nu.Last_Name }}</option>{% endfor %}
                </select>
              </div>
              <div class="form-group">
                <label>Status</label>
                <select name="status">
                  <option value="Registered">Registered</option>
                  <option value="Completed">Completed</option>
                  <option value="No-show">No-show</option>
                </select>
              </div>
            </div>
            <button type="submit" class="btn-primary">Spara besok</button>
          </form>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, pat=pat, doctors=doctors, nurses=nurses, active="patients")


# ═══════════════════════════════════════════════════════
# ADD PRESCRIPTION
# ═══════════════════════════════════════════════════════
@app.route("/patients/<int:pid>/add-prescription", methods=["GET", "POST"])
def add_prescription(pid):
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM Patient WHERE Patient_ID=%s", (pid,))
    pat = cur.fetchone()
    if not pat:
        cur.close(); db.close(); return "Patient hittades inte.", 404
    cur.execute("SELECT Doctor_ID, First_Name, Last_Name FROM Doctor ORDER BY Last_Name")
    doctors = cur.fetchall()

    if request.method == "POST":
        rx_date   = request.form.get("prescription_date", "").strip()
        drug      = request.form.get("drug_name", "").strip()
        dosage    = request.form.get("dosage", "").strip()
        duration  = request.form.get("duration", "").strip()
        instr     = request.form.get("instructions", "").strip()
        doctor_id = request.form.get("doctor_id", "").strip()
        if rx_date and drug and dosage and duration and doctor_id:
            cur.execute("""
                INSERT INTO Prescription
                    (Prescription_Date, Drug_Name, Dosage, Duration, Instructions, Patient_ID, Doctor_ID)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (rx_date, drug, dosage, duration, instr, pid, int(doctor_id)))
            db.commit()
            cur.close(); db.close()
            flash("Recept utfardat.")
            return redirect(url_for("patient_detail", pid=pid))

    cur.close(); db.close()
    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Nytt recept</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <a href="/patients/{{ pat.Patient_ID }}" class="btn-link">&larr; Tillbaka</a>
        <h1 style="margin-top:16px;">Utfarda recept</h1>
        <p>Patient: <strong>{{ pat.First_Name }} {{ pat.Last_Name }}</strong></p>
      </div>
      <div class="card form-wrap">
        <div class="card-header"><h2>Nytt recept</h2></div>
        <div style="padding:24px;">
          <form method="POST">
            <div class="form-grid">
              <div class="form-group"><label>Datum *</label><input type="date" name="prescription_date" required></div>
              <div class="form-group">
                <label>Lakare *</label>
                <select name="doctor_id" required>
                  <option value="">Valj...</option>
                  {% for d in doctors %}<option value="{{ d.Doctor_ID }}">Dr. {{ d.First_Name }} {{ d.Last_Name }}</option>{% endfor %}
                </select>
              </div>
              <div class="form-group"><label>Lakemedel *</label><input type="text" name="drug_name" required></div>
              <div class="form-group"><label>Dosering *</label><input type="text" name="dosage" required></div>
              <div class="form-group form-span2"><label>Varaktighet *</label><input type="text" name="duration" placeholder="T.ex. 7 dagar, Tillsvidare" required></div>
              <div class="form-group form-span2"><label>Instruktioner</label><textarea name="instructions"></textarea></div>
            </div>
            <button type="submit" class="btn-primary">Spara recept</button>
          </form>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, pat=pat, doctors=doctors, active="patients")


# ═══════════════════════════════════════════════════════
# JOURNALS  (4-way JOIN + edit)
# ═══════════════════════════════════════════════════════
@app.route("/journals")
def journals():
    db = get_db(); cur = db.cursor(dictionary=True)
    # 4-way JOIN: Journal_Entry + Patient + Doctor + Visit
    cur.execute("""
        SELECT j.Entry_ID, j.Entry_Date, j.Diagnosis, j.Anamnesis,
               p.First_Name AS PF, p.Last_Name AS PL, p.Patient_ID,
               d.First_Name AS DF, d.Last_Name AS DL,
               v.Reason AS VR
        FROM Journal_Entry j
        JOIN Patient p ON j.Patient_ID = p.Patient_ID
        JOIN Doctor  d ON j.Doctor_ID  = d.Doctor_ID
        JOIN Visit   v ON j.Visit_ID   = v.Visit_ID
        ORDER BY j.Entry_Date DESC
    """)
    entries = cur.fetchall()
    cur.close(); db.close()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Journaler</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <h1>Journalanteckningar</h1>
        <p>Skapas automatiskt via trigger vid varje besoksregistrering.</p>
      </div>
      {{ fh|safe }}
      <div class="card"><div class="card-body">
        <table>
          <thead><tr><th>Datum</th><th>Patient</th><th>Lakare</th><th>Besoksorsak</th><th>Diagnos</th><th></th></tr></thead>
          <tbody>
          {% for e in entries %}
            <tr>
              <td class="mono">{{ e.Entry_Date }}</td>
              <td><a href="/patients/{{ e.Patient_ID }}" class="btn-link" style="font-size:12px;">{{ e.PF }} {{ e.PL }}</a></td>
              <td>Dr. {{ e.DF }} {{ e.DL }}</td>
              <td class="muted">{{ e.VR }}</td>
              <td>{{ e.Diagnosis or "<em style='color:var(--muted)'>Ej ifylld</em>" }}</td>
              <td><a href="/journals/{{ e.Entry_ID }}/edit" class="btn-link">Redigera</a></td>
            </tr>
          {% endfor %}
          </tbody>
        </table>
      </div></div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, entries=entries, fh=flash_html(), active="journals")


@app.route("/journals/<int:eid>/edit", methods=["GET", "POST"])
def journal_edit(eid):
    db = get_db(); cur = db.cursor(dictionary=True)

    if request.method == "POST":
        cur.execute("""
            UPDATE Journal_Entry
            SET Anamnesis=%s, Diagnosis=%s, Treatment_Plan=%s, Notes=%s
            WHERE Entry_ID=%s
        """, (request.form.get("anamnesis","").strip(),
              request.form.get("diagnosis","").strip(),
              request.form.get("treatment_plan","").strip(),
              request.form.get("notes","").strip(), eid))
        db.commit(); cur.close(); db.close()
        flash(f"Journal #{eid} uppdaterades.")
        return redirect(url_for("journals"))

    cur.execute("""
        SELECT j.*, p.First_Name AS PF, p.Last_Name AS PL, v.Reason AS VR
        FROM Journal_Entry j
        JOIN Patient p ON j.Patient_ID=p.Patient_ID
        JOIN Visit   v ON j.Visit_ID  =v.Visit_ID
        WHERE j.Entry_ID=%s
    """, (eid,))
    entry = cur.fetchone()
    cur.close(); db.close()
    if not entry: return "Journal hittades inte.", 404

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Redigera journal</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <a href="/journals" class="btn-link">&larr; Tillbaka</a>
        <h1 style="margin-top:16px;">Redigera journal #{{ entry.Entry_ID }}</h1>
        <p>{{ entry.PF }} {{ entry.PL }} &middot; Besok: {{ entry.VR }}</p>
      </div>
      <div class="card form-wrap">
        <div class="card-header"><h2>Journalinnehall</h2></div>
        <div style="padding:24px;">
          <form method="POST" style="display:flex;flex-direction:column;gap:16px;">
            {% for field, lbl in [("anamnesis","Anamnes"),("diagnosis","Diagnos"),("treatment_plan","Behandlingsplan"),("notes","Noteringar")] %}
            <div class="form-group">
              <label>{{ lbl }}</label>
              <textarea name="{{ field }}" rows="3">{{ entry[field] or "" }}</textarea>
            </div>
            {% endfor %}
            <div><button type="submit" class="btn-primary">Spara journalanteckning</button></div>
          </form>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, entry=entry, active="journals")


# ═══════════════════════════════════════════════════════
# LAB TESTS  →  calls UpdateLabResult stored procedure
# ═══════════════════════════════════════════════════════
@app.route("/labtests")
def labtests():
    db = get_db(); cur = db.cursor(dictionary=True)
    # JOIN: Lab_Test + Patient + Doctor
    cur.execute("""
        SELECT lt.Test_ID, lt.Test_Name, lt.Test_Date, lt.Result, lt.Status,
               p.First_Name AS PF, p.Last_Name AS PL, p.Patient_ID,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Lab_Test lt
        JOIN Patient p ON lt.Patient_ID = p.Patient_ID
        JOIN Doctor  d ON lt.Doctor_ID  = d.Doctor_ID
        ORDER BY lt.Test_Date DESC
    """)
    tests = cur.fetchall()
    cur.close(); db.close()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Labbtester</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header"><h1>Labbtester</h1><p>Uppdatera resultat via lagrad procedur (UpdateLabResult).</p></div>
      {{ fh|safe }}
      <div class="card"><div class="card-body">
        <table>
          <thead><tr><th>#</th><th>Test</th><th>Patient</th><th>Lakare</th><th>Datum</th><th>Status</th><th>Resultat</th><th></th></tr></thead>
          <tbody>
          {% for t in tests %}
            <tr>
              <td class="mono">{{ t.Test_ID }}</td>
              <td><strong>{{ t.Test_Name }}</strong></td>
              <td><a href="/patients/{{ t.Patient_ID }}" class="btn-link" style="font-size:12px;">{{ t.PF }} {{ t.PL }}</a></td>
              <td>Dr. {{ t.DF }} {{ t.DL }}</td>
              <td class="mono">{{ t.Test_Date }}</td>
              <td>{{ badge(t.Status)|safe }}</td>
              <td class="muted">{{ t.Result or "-" }}</td>
              <td>{% if t.Status != 'Completed' %}<a href="/labtests/{{ t.Test_ID }}/update" class="btn-link">Uppdatera</a>{% endif %}</td>
            </tr>
          {% endfor %}
          </tbody>
        </table>
      </div></div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, tests=tests, badge=badge, fh=flash_html(), active="labtests")


@app.route("/labtests/<int:tid>/update", methods=["GET", "POST"])
def labtest_update(tid):
    db = get_db(); cur = db.cursor(dictionary=True)

    if request.method == "POST":
        result = request.form.get("result", "").strip()
        status = request.form.get("status", "Completed")
        # Calls stored procedure UpdateLabResult
        cur.callproc("UpdateLabResult", (tid, result, status))
        db.commit(); cur.close(); db.close()
        flash(f"Labbtest #{tid} uppdaterades via stored procedure UpdateLabResult.")
        return redirect(url_for("labtests"))

    # JOIN: Lab_Test + Patient
    cur.execute("""
        SELECT lt.*, p.First_Name AS PF, p.Last_Name AS PL
        FROM Lab_Test lt JOIN Patient p ON lt.Patient_ID=p.Patient_ID
        WHERE lt.Test_ID=%s
    """, (tid,))
    test = cur.fetchone()
    cur.close(); db.close()
    if not test: return "Test hittades inte.", 404

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Uppdatera labbtest</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <a href="/labtests" class="btn-link">&larr; Tillbaka</a>
        <h1 style="margin-top:16px;">Uppdatera labbresultat</h1>
        <p>{{ test.Test_Name }} &middot; {{ test.PF }} {{ test.PL }}</p>
      </div>
      <div class="card form-wrap">
        <div class="card-header"><h2>Resultat (via stored procedure UpdateLabResult)</h2></div>
        <div style="padding:24px;">
          <form method="POST" style="display:flex;flex-direction:column;gap:16px;">
            <div class="form-group"><label>Resultat</label><textarea name="result" rows="3">{{ test.Result or "" }}</textarea></div>
            <div class="form-group">
              <label>Status</label>
              <select name="status">
                <option value="In Progress" {% if test.Status=="In Progress" %}selected{% endif %}>In Progress</option>
                <option value="Completed"   {% if test.Status=="Completed"   %}selected{% endif %}>Completed</option>
              </select>
            </div>
            <div><button type="submit" class="btn-primary">Spara</button></div>
          </form>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, test=test, active="labtests")


# ═══════════════════════════════════════════════════════
# REFERRALS  (create + accept)
# ═══════════════════════════════════════════════════════
@app.route("/referrals")
def referrals():
    db = get_db(); cur = db.cursor(dictionary=True)
    # Query 2 – multi-table JOIN: Referral + Patient + Doctor
    cur.execute("""
        SELECT r.Referral_ID, r.Referral_Date, r.Referred_To, r.Reason, r.Status,
               p.First_Name AS PF, p.Last_Name AS PL, p.Patient_ID,
               d.First_Name AS DF, d.Last_Name AS DL
        FROM Referral r
        JOIN Patient p ON r.Patient_ID = p.Patient_ID
        JOIN Doctor  d ON r.Doctor_ID  = d.Doctor_ID
        ORDER BY r.Status='Pending' DESC, r.Referral_Date DESC
    """)
    all_ref = cur.fetchall()
    cur.execute("SELECT Doctor_ID, First_Name, Last_Name FROM Doctor ORDER BY Last_Name")
    doctors = cur.fetchall()
    cur.execute("SELECT Patient_ID, First_Name, Last_Name FROM Patient ORDER BY Last_Name")
    pats = cur.fetchall()
    cur.close(); db.close()

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Remisser</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header"><h1>Remisser</h1><p>Skapa och hantera remisser till specialister.</p></div>
      {{ fh|safe }}

      <div class="card" style="margin-bottom:28px;">
        <div class="card-header"><h2>Ny remiss</h2></div>
        <div style="padding:24px;">
          <form method="POST" action="/referrals/new">
            <div class="form-grid">
              <div class="form-group">
                <label>Patient *</label>
                <select name="patient_id" required>
                  {% for p in pats %}<option value="{{ p.Patient_ID }}">{{ p.First_Name }} {{ p.Last_Name }}</option>{% endfor %}
                </select>
              </div>
              <div class="form-group">
                <label>Lakare *</label>
                <select name="doctor_id" required>
                  {% for d in doctors %}<option value="{{ d.Doctor_ID }}">Dr. {{ d.First_Name }} {{ d.Last_Name }}</option>{% endfor %}
                </select>
              </div>
              <div class="form-group"><label>Remitteras till *</label><input type="text" name="referred_to" placeholder="T.ex. Kardiologimottagningen" required></div>
              <div class="form-group"><label>Datum *</label><input type="date" name="referral_date" required></div>
              <div class="form-group form-span2"><label>Anledning *</label><textarea name="reason" rows="2" required></textarea></div>
            </div>
            <button type="submit" class="btn-primary">Skapa remiss</button>
          </form>
        </div>
      </div>

      <div class="card"><div class="card-body">
        <table>
          <thead><tr><th>Datum</th><th>Patient</th><th>Lakare</th><th>Remitterad till</th><th>Anledning</th><th>Status</th><th></th></tr></thead>
          <tbody>
          {% for r in all_ref %}
            <tr>
              <td class="mono">{{ r.Referral_Date }}</td>
              <td><a href="/patients/{{ r.Patient_ID }}" class="btn-link" style="font-size:12px;">{{ r.PF }} {{ r.PL }}</a></td>
              <td>Dr. {{ r.DF }} {{ r.DL }}</td>
              <td>{{ r.Referred_To }}</td>
              <td class="muted">{{ r.Reason }}</td>
              <td>{{ badge(r.Status)|safe }}</td>
              <td>{% if r.Status=='Pending' %}<a href="/referrals/{{ r.Referral_ID }}/accept" class="btn-link">Acceptera</a>{% endif %}</td>
            </tr>
          {% endfor %}
          </tbody>
        </table>
      </div></div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, all_ref=all_ref, doctors=doctors, pats=pats,
         badge=badge, fh=flash_html(), active="referrals")


@app.route("/referrals/new", methods=["POST"])
def referral_new():
    db = get_db(); cur = db.cursor()
    cur.execute("""
        INSERT INTO Referral (Referral_Date, Referred_To, Reason, Status, Patient_ID, Doctor_ID)
        VALUES (%s, %s, %s, 'Pending', %s, %s)
    """, (request.form["referral_date"], request.form["referred_to"].strip(),
          request.form["reason"].strip(), request.form["patient_id"], request.form["doctor_id"]))
    db.commit(); cur.close(); db.close()
    flash("Remiss skapad.")
    return redirect(url_for("referrals"))


@app.route("/referrals/<int:rid>/accept")
def referral_accept(rid):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE Referral SET Status='Accepted' WHERE Referral_ID=%s", (rid,))
    db.commit(); cur.close(); db.close()
    flash(f"Remiss #{rid} accepterades.")
    return redirect(url_for("referrals"))


# ═══════════════════════════════════════════════════════
# STATISTICS
# ═══════════════════════════════════════════════════════
@app.route("/stats")
def stats():
    db = get_db(); cur = db.cursor(dictionary=True)

    # Aggregation + GROUP BY: visits per doctor
    cur.execute("""
        SELECT d.First_Name, d.Last_Name, d.Specialization,
               COUNT(v.Visit_ID) AS Total_Visits
        FROM Doctor d
        LEFT JOIN Visit v ON d.Doctor_ID=v.Doctor_ID
        GROUP BY d.Doctor_ID, d.First_Name, d.Last_Name, d.Specialization
        ORDER BY Total_Visits DESC
    """)
    doc_stats = cur.fetchall()

    # Aggregation + GROUP BY: lab test status counts
    cur.execute("SELECT Status, COUNT(*) AS Total FROM Lab_Test GROUP BY Status")
    lab_stats = cur.fetchall()

    # Aggregation + GROUP BY + LEFT JOIN: prescriptions per patient
    cur.execute("""
        SELECT p.First_Name, p.Last_Name,
               COUNT(pr.Prescription_ID) AS Total_Prescriptions
        FROM Patient p
        LEFT JOIN Prescription pr ON p.Patient_ID=pr.Patient_ID
        GROUP BY p.Patient_ID, p.First_Name, p.Last_Name
        ORDER BY Total_Prescriptions DESC
    """)
    rx_stats = cur.fetchall()

    cur.close(); db.close()
    mv = max((d["Total_Visits"] for d in doc_stats), default=1) or 1
    mr = max((p["Total_Prescriptions"] for p in rx_stats), default=1) or 1

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Statistik</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header"><h1>Statistik</h1><p>Aggregerad data over lakare, labbtester och recept.</p></div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-bottom:24px;">
        <div class="card">
          <div class="card-header"><h2>Besok per lakare</h2></div>
          <div class="stat-list">
          {% for d in doc_stats %}
            <div class="stat-row">
              <div><div class="name">Dr. {{ d.First_Name }} {{ d.Last_Name }}</div><div class="sub">{{ d.Specialization }}</div></div>
              <div class="bar-wrap"><div class="bar-fill" style="width:{{ (d.Total_Visits/mv*100)|int }}%"></div></div>
              <div class="count">{{ d.Total_Visits }}</div>
            </div>
          {% endfor %}
          </div>
        </div>
        <div class="card">
          <div class="card-header"><h2>Labbtester per status</h2></div>
          <div class="stat-list">
          {% for l in lab_stats %}
            <div class="stat-row">
              <div class="name">{{ badge(l.Status)|safe }}</div>
              <div class="count">{{ l.Total }}</div>
            </div>
          {% endfor %}
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header"><h2>Recept per patient</h2></div>
        <div class="stat-list">
        {% for p in rx_stats %}
          <div class="stat-row">
            <div class="name">{{ p.First_Name }} {{ p.Last_Name }}</div>
            <div class="bar-wrap"><div class="bar-fill" style="width:{{ (p.Total_Prescriptions/mr*100)|int }}%"></div></div>
            <div class="count">{{ p.Total_Prescriptions }}</div>
          </div>
        {% endfor %}
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, doc_stats=doc_stats, lab_stats=lab_stats,
         rx_stats=rx_stats, mv=mv, mr=mr, badge=badge, active="stats")


# ═══════════════════════════════════════════════════════
# ADD PATIENT
# ═══════════════════════════════════════════════════════
@app.route("/patients/new", methods=["GET", "POST"])
def patient_new():
    if request.method == "POST":
        pnr       = request.form.get("personnummer", "").strip()
        first     = request.form.get("first_name", "").strip()
        last      = request.form.get("last_name", "").strip()
        dob       = request.form.get("date_of_birth", "").strip()
        phone     = request.form.get("phone", "").strip()
        email     = request.form.get("email", "").strip()
        address   = request.form.get("address", "").strip()
        emergency = request.form.get("emergency_contact", "").strip()

        if pnr and first and last and dob:
            db = get_db(); cur = db.cursor()
            cur.execute("""
                INSERT INTO Patient
                    (Personnummer, First_Name, Last_Name, Date_of_Birth,
                     Phone, Email, Address, Emergency_Contact)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (pnr, first, last, dob, phone, email, address, emergency))
            db.commit()
            new_id = cur.lastrowid
            cur.close(); db.close()
            flash(f"Patient {first} {last} registrerades.")
            return redirect(url_for("patient_detail", pid=new_id))

    return render_template_string("""
    <!DOCTYPE html><html lang="sv"><head>{{ s|safe }}<title>Ny patient</title></head><body>
    {{ n|safe }}
    <main class="main">
      <div class="page-header">
        <a href="/patients" class="btn-link">&larr; Tillbaka</a>
        <h1 style="margin-top:16px;">Registrera ny patient</h1>
      </div>
      {{ fh|safe }}
      <div class="card form-wrap">
        <div class="card-header"><h2>Patientuppgifter</h2></div>
        <div style="padding:24px;">
          <form method="POST">
            <div class="form-grid">
              <div class="form-group"><label>Personnummer *</label><input type="text" name="personnummer" placeholder="YYYYMMDDXXXX" required></div>
              <div class="form-group"><label>Födelsedatum *</label><input type="date" name="date_of_birth" required></div>
              <div class="form-group"><label>Förnamn *</label><input type="text" name="first_name" required></div>
              <div class="form-group"><label>Efternamn *</label><input type="text" name="last_name" required></div>
              <div class="form-group"><label>Telefon</label><input type="text" name="phone" placeholder="070-XXX-XXXX"></div>
              <div class="form-group"><label>E-post</label><input type="email" name="email"></div>
              <div class="form-group form-span2"><label>Adress</label><input type="text" name="address" placeholder="Gatan X, Stad"></div>
              <div class="form-group form-span2"><label>Nödkontakt</label><input type="text" name="emergency_contact" placeholder="Namn: 070-XXX-XXXX"></div>
            </div>
            <button type="submit" class="btn-primary">Registrera patient</button>
          </form>
        </div>
      </div>
    </main></body></html>
    """, s=BASE_STYLE, n=NAV, fh=flash_html(), active="patients")


if __name__ == "__main__":
    app.run(debug=True)
