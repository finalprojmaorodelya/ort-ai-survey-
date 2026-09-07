# דשבורד מוסמך AI – רשת אורט
מגישים: אודליה מתתוב ומאור אהרון

## גישה לאפליקציה בענן

**כתובת ייצור:** https://ort-ai-survey.onrender.com

## הפעלה מקומית

```bash
pip install -r requirements.txt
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
המפתח מוגדר כ-environment variable בשם `GEMINI_API_KEY` — ניתן לקבל מפתח מ-https://aistudio.google.com/apikey

## טכנולוגיות
- Backend: Python + Flask
- Database: PostgreSQL (Neon) בענן / SQLite בסביבה מקומית
- Frontend: HTML + Bootstrap 5 RTL + Chart.js
- AI: Google Gemini 2.5 Flash
- Hosting: Render.com

## פריסה בענן
האפליקציה פרוסה על Render.com עם מסד נתונים PostgreSQL של Neon.

**משתני סביבה נדרשים:**
- `DATABASE_URL` — כתובת חיבור ל-PostgreSQL
- `GEMINI_API_KEY` — מפתח API של Google Gemini
- `ADMIN_PASSWORD` — סיסמת ניהול משתמשים (ברירת מחדל: ort-admin-2025)
- `SECRET_KEY` — מפתח הצפנת session (נוצר אוטומטית על ידי Render)

**ניהול משתמשים:**
כניסה לפאנל הניהול: `/admin/users` עם סיסמת ה-admin
אין צורך בסיסמה להתחברות — כניסה לפי שם משתמש בלבד

**אתחול אוטומטי:**
בהפעלה ראשונה המערכת מאכלסת אוטומטית את בתי הספר (117) והשאלות (24).
נתוני דמה (34 סקרים) נטענים בנפרד דרך `seed_data.py`.
