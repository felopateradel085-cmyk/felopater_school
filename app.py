import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime, timedelta
app = Flask(__name__)
app.secret_key = 'felopater_academy_2026_premium'
app.permanent_session_lifetime = timedelta(days=30)
BASE_UPLOAD = 'static/uploads'
CLASSES = ['1sec', '2sec', '3sec']
# إضافة المواد إلى قائمة موجودة مسبقاً
SUBJECTS = ["عربي", "بحتة", "تطبيقية", "كيمياء", "فيزياء", "أحياء", "إنجليزي"]
# طباعة القائمة للتأكد

def init_db():
    conn = sqlite3.connect('platform.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS students 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       name TEXT, phone TEXT, code TEXT, grade TEXT)''')
    conn.commit()
    conn.close()
    for cls in CLASSES:
        for sub in SUBJECTS:
            path = os.path.join(BASE_UPLOAD, cls, sub)
            if not os.path.exists(path): os.makedirs(path)

init_db()

ADMIN_USER, ADMIN_PASS ="admin", "felopater1252010"


@app.route('/')
def index(): return render_template('login_student.html')

@app.route('/admin_login')
def admin_login_page(): return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    if request.form.get('username') == ADMIN_USER and request.form.get('password') == ADMIN_PASS:
        session['admin'] = True
        return redirect(url_for('admin_panel'))
    return "خطأ في بيانات الإدارة"

@app.route('/admin')
def admin_panel():
    if not session.get('admin'): return redirect(url_for('admin_login_page'))
    conn = sqlite3.connect('platform.db'); cursor = conn.cursor()
    cursor.execute("SELECT * FROM students"); students = cursor.fetchall(); conn.close()
    structure = {cls: {sub: os.listdir(os.path.join(BASE_UPLOAD, cls, sub)) for sub in SUBJECTS} for cls in CLASSES}
    return render_template('admin.html', structure=structure, subjects=SUBJECTS, classes=CLASSES, students=students)

@app.route('/add_student', methods=['POST'])
def add_student():
    if not session.get('admin'): return redirect(url_for('admin_login_page'))
    conn = sqlite3.connect('platform.db'); cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, phone, code, grade) VALUES (?, ?, ?, ?)", 
                   (request.form.get('name'), request.form.get('phone'), request.form.get('code'), request.form.get('grade')))
    conn.commit(); conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/upload', methods=['POST'])
def upload_file():
    if not session.get('admin'): return redirect(url_for('admin_login_page'))
    file = request.files['file']
    if file: file.save(os.path.join(BASE_UPLOAD, request.form.get('class'), request.form.get('subject'), file.filename))
    return redirect(url_for('admin_panel'))

@app.route('/delete/<cls>/<sub>/<f>')
def delete_file(cls, sub, f):
    if session.get('admin'): os.remove(os.path.join(BASE_UPLOAD, cls, sub, f))
    return redirect(url_for('admin_panel'))

@app.route('/student_login', methods=['POST'])
def student_login():
    conn = sqlite3.connect('platform.db'); cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE phone=? AND code=?", (request.form.get('phone'), request.form.get('code')))
    s = cursor.fetchone(); conn.close()
    if s: session['student_id'], session['grade'] = s[0], s[4]; return redirect(url_for('student_home'))
    return "بيانات الدخول غير صحيحة"

@app.route('/student_home')
def student_home():
    if not session.get('student_id'): return redirect(url_for('index'))
    grade = session.get('grade')
    content = {sub: os.listdir(os.path.join(BASE_UPLOAD, grade, sub)) for sub in SUBJECTS}
    return render_template('student_home.html', content=content, grade=grade)

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('index'))

if __name__ == '__main__': app.run(debug=True)
@app.route('/student_login', methods=['POST'])
def student_login():
    phone = request.form.get('phone')
    code = request.form.get('code')
    
    conn = sqlite3.connect('platform.db')
    cursor = conn.cursor()
    # بنشوف لو الطالب موجود فعلاً في قاعدة البيانات
    cursor.execute("SELECT * FROM students WHERE phone=? AND code=?", (phone, code))
    s = cursor.fetchone()
    conn.close()
    
    if s:
        # السطر ده بيخلي المتصفح يحفظ الطالب لمدة شهر
        session.permanent = True 
        session['student_id'], session['grade'] = s[0], s[4]
        return redirect(url_for('student_home'))
    
    return "رقم الهاتف أو الكود غير صحيح"