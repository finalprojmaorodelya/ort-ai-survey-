# דשבורד מוסמך AI – רשת אורט
מגישים: אודליה מתתוב ומאור אהרון

## הפעלה

```bash
pip install flask flask-sqlalchemy google-genai
python init_db.py
python seed_data.py
python app.py
```

פתח דפדפן: **http://localhost:5000**

> הדאטאבייס כולל נתוני דמה מוכנים — אפשר לדלג על init_db ו-seed_data אם surveys.db כבר קיים בתיקיית instance

## מה המערכת עושה
- **ניהול סקרים** — רשימת כל הסקרים + מילוי סקר חדש (בחירת בית ספר + רבעון + 10 שאלות)
- **מבט מנהל ביס** — גרף עכביש לפי קטגוריות מול ממוצע רשתי + ניתוח AI אמיתי
- **מבט הנהלת רשת** — פאי של 5 בתי הספר המובילים + דירוג

## ניתוח AI
המערכת משתמשת ב-Gemini 2.5 Flash של Google.
המפתח נמצא בקובץ `config.py` — ניתן להחליפו במפתח אחר מ-https://aistudio.google.com/apikey

## טכנולוגיות
- Backend: Python + Flask
- Database: SQLite + SQLAlchemy
- Frontend: HTML + Bootstrap 5 RTL + Chart.js
- AI: Google Gemini 2.5 Flash
