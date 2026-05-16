# מוסיף נתוני דמה לבסיס הנתונים — ניתן להריץ כמה פעמים בבטחה
from app import app
from models import db, School, Survey, SurveyAnswer, Question
from datetime import datetime

# 8 בתי ספר עם מגמות שונות לאורך 6 רבעונים
# כל שורה: 9 ציונים (שאלות 1-9 המספריות), לכל רבעון
SEED = [
    {
        'name': 'גבעתיים - קרייזמן',
        'quarters': ['Q123','Q223','Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2023,1,15), datetime(2023,7,10), datetime(2024,1,20),
                    datetime(2024,7,15), datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [5,5,4,5,5,4,5,4,5],
            [5,5,5,5,5,5,5,4,5],
            [5,5,5,5,5,5,5,5,5],
            [5,5,5,5,5,5,5,5,5],
            [5,5,5,5,5,5,5,5,5],
            [5,5,5,5,5,5,5,5,5],
        ],
        'text': 'אין אתגרים משמעותיים — הצוות מחויב ותשתיות מעולות',
    },
    {
        'name': 'תל-אביב - סינגאלובסקי',
        'quarters': ['Q123','Q223','Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2023,1,15), datetime(2023,7,10), datetime(2024,1,20),
                    datetime(2024,7,15), datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [2,2,1,3,2,2,2,1,2],
            [2,3,2,3,2,2,3,2,2],
            [3,3,3,4,3,3,3,3,3],
            [3,4,3,4,3,4,3,3,4],
            [4,4,4,5,4,4,4,4,4],
            [5,4,4,5,4,5,4,4,5],
        ],
        'text': 'ההתנגדות של חלק מהמורים לשינוי הייתה האתגר המרכזי',
    },
    {
        'name': 'חיפה הכרמל',
        'quarters': ['Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2024,1,20), datetime(2024,7,15),
                    datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [3,3,3,3,3,3,3,3,3],
            [3,3,3,3,3,3,3,3,3],
            [3,3,3,3,3,3,3,3,3],
            [3,3,3,3,3,3,3,3,3],
        ],
        'text': 'המחסור בתקציב ייעודי לרכישת כלי AI הוא האתגר המרכזי',
    },
    {
        'name': 'נתניה - גוטמן',
        'quarters': ['Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2024,1,20), datetime(2024,7,15),
                    datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [3,2,3,3,2,3,2,3,2],
            [3,3,3,3,3,3,3,3,3],
            [4,3,4,4,3,4,3,3,4],
            [4,4,4,4,4,4,4,4,4],
        ],
        'text': 'היעדר השתלמויות מתאימות למורים מקשה על השילוב',
    },
    {
        'name': 'רמת-גן - אבין',
        'quarters': ['Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2024,1,20), datetime(2024,7,15),
                    datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [5,4,5,2,2,5,4,4,4],
            [5,4,5,2,2,5,4,4,4],
            [5,5,5,3,3,5,5,5,5],
            [5,5,5,4,4,5,5,5,5],
        ],
        'text': 'תשתיות האינטרנט אינן מספיקות לשימוש נרחב',
    },
    {
        'name': 'חולון למדע ולטכנולוגיה',
        'quarters': ['Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2024,1,20), datetime(2024,7,15),
                    datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [4,5,4,5,5,4,4,4,5],
            [4,5,4,5,5,4,5,4,5],
            [5,5,5,5,5,5,5,5,5],
            [5,5,5,5,5,5,5,5,5],
        ],
        'text': 'חוסר בתקן ייעודי לרכז AI בבית הספר',
    },
    {
        'name': 'ירושלים - חרמץ, גבעת-רם',
        'quarters': ['Q124','Q224','Q125','Q225'],
        'dates':   [datetime(2024,1,20), datetime(2024,7,15),
                    datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [1,1,2,1,1,2,1,1,1],
            [2,2,2,2,2,2,2,2,2],
            [2,2,3,2,2,3,2,2,2],
            [2,3,3,2,2,3,2,2,3],
        ],
        'text': 'קשיים תקציביים וחוסר מודעות להזדמנויות AI בחינוך',
    },
    {
        'name': 'עכו - שמריהו בירן',
        'quarters': ['Q125','Q225'],
        'dates':   [datetime(2025,1,18), datetime(2025,7,12)],
        'scores':  [
            [2,2,2,2,1,2,2,2,2],
            [2,2,2,2,2,2,2,2,2],
        ],
        'text': 'תשתיות ישנות ומחסור חמור בציוד קצה',
    },
]


def seed():
    with app.app_context():
        questions = Question.query.order_by(Question.question_id).all()
        numeric_qs = [q for q in questions if q.question_type == 'numeric']
        text_qs    = [q for q in questions if q.question_type == 'text']

        added = 0
        for entry in SEED:
            school = School.query.filter_by(school_name=entry['name']).first()
            if not school:
                print(f"לא נמצא: {entry['name']}")
                continue

            for quarter, date, scores in zip(entry['quarters'], entry['dates'], entry['scores']):
                if Survey.query.filter_by(school_id=school.school_id, quarter=quarter).first():
                    continue

                sv = Survey(school_id=school.school_id, quarter=quarter, submitted_at=date)
                db.session.add(sv)
                db.session.flush()

                for j, q in enumerate(numeric_qs):
                    val = scores[j] if j < len(scores) else 3
                    db.session.add(SurveyAnswer(survey_id=sv.survey_id, question_id=q.question_id, numeric_answer=val))

                for q in text_qs:
                    db.session.add(SurveyAnswer(survey_id=sv.survey_id, question_id=q.question_id, text_answer=entry['text']))

                added += 1

        db.session.commit()
        print(f"נוספו {added} סקרי דמה.")


if __name__ == '__main__':
    seed()
