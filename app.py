import json
import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, School, Survey, Question, SurveyAnswer
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///surveys.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'ort-survey-secret-key-2025'

db.init_app(app)

CATEGORIES = [
    'מדיניות ומינהל',
    'תשתיות ואמצעי קצה',
    'פדגוגיה - הוראה',
    'פדגוגיה - למידה והערכה',
    'פיתוח מקצועי',
]


def calc_category_scores(survey_id):
    answers = (
        db.session.query(SurveyAnswer, Question)
        .join(Question)
        .filter(SurveyAnswer.survey_id == survey_id)
        .filter(Question.question_type == 'numeric')
        .all()
    )
    cat_buckets = {cat: [] for cat in CATEGORIES}
    for answer, question in answers:
        if question.category in cat_buckets and answer.numeric_answer:
            cat_buckets[question.category].append(answer.numeric_answer)
    return {
        cat: round(sum(v) / len(v), 2) if v else 0
        for cat, v in cat_buckets.items()
    }


def calc_school_avg(school_id):
    surveys = Survey.query.filter_by(school_id=school_id).all()
    if not surveys:
        return 0
    totals = []
    for sv in surveys:
        scores = [s for s in calc_category_scores(sv.survey_id).values() if s > 0]
        if scores:
            totals.append(sum(scores) / len(scores))
    return round(sum(totals) / len(totals), 2) if totals else 0


def calc_network_avg():
    school_ids = [r[0] for r in db.session.query(Survey.school_id).distinct().all()]
    cat_buckets = {cat: [] for cat in CATEGORIES}
    for sid in school_ids:
        for sv in Survey.query.filter_by(school_id=sid).all():
            for cat, score in calc_category_scores(sv.survey_id).items():
                if score > 0:
                    cat_buckets[cat].append(score)
    return {cat: round(sum(v) / len(v), 2) if v else 0 for cat, v in cat_buckets.items()}


# ── ניהול סקרים ────────────────────────────────────────────────────

@app.route('/')
def index():
    surveys = (
        db.session.query(Survey)
        .join(School)
        .order_by(Survey.submitted_at.desc())
        .all()
    )
    return render_template('index.html', surveys=surveys)


@app.route('/survey/new')
def new_survey():
    schools = School.query.order_by(School.school_name).all()
    questions = Question.query.order_by(Question.question_id).all()
    current_year = datetime.now().year
    years = list(range(current_year - 2, current_year + 2))
    return render_template('survey_form.html', schools=schools, questions=questions, years=years)


@app.route('/survey/submit', methods=['POST'])
def submit_survey():
    school_id = request.form.get('school_id')
    quarter_num = request.form.get('quarter_num')
    year = request.form.get('year')

    if not school_id or not quarter_num or not year:
        flash('נא למלא את כל השדות הנדרשים.', 'danger')
        return redirect(url_for('new_survey'))

    quarter = f'Q{quarter_num}{str(year)[-2:]}'
    questions = Question.query.order_by(Question.question_id).all()

    for q in questions:
        val = request.form.get(f'q_{q.question_id}', '').strip()
        if q.question_type == 'numeric' and not val:
            flash('נא לענות על כל השאלות המספריות.', 'danger')
            return redirect(url_for('new_survey'))

    survey = Survey(school_id=int(school_id), quarter=quarter, submitted_at=datetime.now())
    db.session.add(survey)
    db.session.flush()

    for q in questions:
        val = request.form.get(f'q_{q.question_id}', '').strip()
        if q.question_type == 'numeric':
            answer = SurveyAnswer(survey_id=survey.survey_id, question_id=q.question_id, numeric_answer=int(val))
        else:
            answer = SurveyAnswer(survey_id=survey.survey_id, question_id=q.question_id, text_answer=val)
        db.session.add(answer)

    db.session.commit()
    flash('הסקר נשמר בהצלחה!', 'success')
    return redirect(url_for('index'))


@app.route('/survey/<int:survey_id>')
def view_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    answers = (
        db.session.query(SurveyAnswer, Question)
        .join(Question)
        .filter(SurveyAnswer.survey_id == survey_id)
        .order_by(Question.question_id)
        .all()
    )
    return render_template('survey_view.html', survey=survey, answers=answers)


# ── מבט מנהל ביס ───────────────────────────────────────────────────

@app.route('/dashboard/school')
def dashboard_school():
    schools_with_surveys = (
        db.session.query(School)
        .join(Survey)
        .distinct()
        .order_by(School.school_name)
        .all()
    )

    selected_id = request.args.get('school_id', type=int)
    selected_school = None
    radar_data = None
    network_avg_data = None
    surveys_timeline = []

    if selected_id:
        selected_school = School.query.get_or_404(selected_id)
        surveys = Survey.query.filter_by(school_id=selected_id).order_by(Survey.submitted_at).all()

        if surveys:
            radar_data = calc_category_scores(surveys[-1].survey_id)
            network_avg_data = calc_network_avg()

            for sv in surveys:
                cs = calc_category_scores(sv.survey_id)
                answers = (
                    db.session.query(SurveyAnswer, Question)
                    .join(Question)
                    .filter(SurveyAnswer.survey_id == sv.survey_id)
                    .order_by(Question.question_id)
                    .all()
                )
                surveys_timeline.append({
                    'survey_id': sv.survey_id,
                    'quarter': sv.quarter,
                    'date': sv.submitted_at.strftime('%d/%m/%Y'),
                    'scores': cs,
                    'answers': answers,
                })

    return render_template('dashboard_school.html',
        schools=schools_with_surveys,
        selected_school=selected_school,
        selected_id=selected_id,
        categories=CATEGORIES,
        radar_data=json.dumps(list(radar_data.values())) if radar_data else None,
        network_avg=json.dumps(list(network_avg_data.values())) if network_avg_data else None,
        surveys_timeline=surveys_timeline,
    )


@app.route('/dashboard/school/analyze', methods=['POST'])
def analyze_school():
    school_id = request.json.get('school_id')
    school = School.query.get_or_404(school_id)
    surveys = Survey.query.filter_by(school_id=school_id).order_by(Survey.submitted_at).all()

    if not surveys:
        return jsonify({'error': 'אין נתוני סקרים לבית ספר זה.'}), 400

    survey_blocks = []
    for sv in surveys:
        answers = (
            db.session.query(SurveyAnswer, Question)
            .join(Question)
            .filter(SurveyAnswer.survey_id == sv.survey_id)
            .order_by(Question.question_id)
            .all()
        )
        lines = [f"רבעון: {sv.quarter}"]
        for ans, q in answers:
            if q.question_type == 'numeric':
                lines.append(f"  {q.question_text}: {ans.numeric_answer}/5")
            else:
                lines.append(f"  {q.question_text}: {ans.text_answer or '—'}")
        survey_blocks.append('\n'.join(lines))

    prompt = f"""אתה מומחה לשילוב בינה מלאכותית במערכות חינוך.
להלן תוצאות סקרי "בית ספר מוסמך AI" של בית הספר "{school.school_name}" ברשת אורט לאורך הזמן:

{chr(10).join(survey_blocks)}

אנא ספק ניתוח מקצועי הכולל:
1. **מגמות לאורך הזמן** — באיזה תחומים חלה התקדמות או ירידה
2. **נקודות חוזק** — מה עובד טוב
3. **תחומים לשיפור** — מה מצריך תשומת לב
4. **המלצות** — 2-3 צעדים מעשיים ספציפיים

ענה בעברית, בצורה ברורה ומאורגנת. היה ספציפי לנתונים."""

    from config import GEMINI_API_KEY
    api_key = GEMINI_API_KEY or os.environ.get('GEMINI_API_KEY', '')

    if not api_key:
        # Demo mode — generates a dynamic response based on real school data
        all_cat_scores = [calc_category_scores(sv.survey_id) for sv in surveys]
        first = all_cat_scores[0]
        last  = all_cat_scores[-1]

        improved = [c for c in CATEGORIES if last[c] > first[c]]
        declined = [c for c in CATEGORIES if last[c] < first[c]]
        strong   = sorted(last, key=lambda c: last[c], reverse=True)[:2]
        weak     = sorted(last, key=lambda c: last[c])[:2]

        trend_text = (
            f"ניתן לראות שיפור ב: {', '.join(improved)}." if improved
            else "לא נרשם שיפור משמעותי בין הסקר הראשון לאחרון."
        )
        decline_text = (
            f"ירידה קלה נרשמה ב: {', '.join(declined)}." if declined else ""
        )

        demo = f"""**ניתוח בית הספר "{school.school_name}"** *(מצב הדגמה — הוסף ANTHROPIC_API_KEY לניתוח אמיתי)*

**1. מגמות לאורך הזמן** ({surveys[0].quarter} עד {surveys[-1].quarter})
{trend_text} {decline_text}
הציון הכולל עבר מ-{round(sum(first.values())/len(CATEGORIES),1)} ל-{round(sum(last.values())/len(CATEGORIES),1)} מתוך 5.

**2. נקודות חוזק**
- {strong[0]}: ציון {last[strong[0]]}/5 — תחום מוביל בבית הספר.
- {strong[1]}: ציון {last[strong[1]]}/5 — ביצועים טובים יחסית לרשת.

**3. תחומים לשיפור**
- {weak[0]}: ציון {last[weak[0]]}/5 — מצריך תשומת לב דחופה.
- {weak[1]}: ציון {last[weak[1]]}/5 — פוטנציאל לשיפור משמעותי.

**4. המלצות**
1. להשקיע בתחום "{weak[0]}" — קיים פער ניכר מהממוצע הרשתי.
2. לבנות על החוזקה ב"{strong[0]}" ולהפיץ את הניסיון לשאר הצוות.
3. להגדיר יעדים מדידים לרבעון הבא עם דגש על {weak[1]}."""
        return jsonify({'insights': demo})

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
        return jsonify({'insights': response.text})
    except Exception as e:
        return jsonify({'error': f'שגיאה: {str(e)}'}), 500


# ── מבט הנהלת רשת ──────────────────────────────────────────────────

@app.route('/dashboard/network')
def dashboard_network():
    school_ids = [r[0] for r in db.session.query(Survey.school_id).distinct().all()]

    school_scores = []
    for sid in school_ids:
        school = School.query.get(sid)
        avg = calc_school_avg(sid)
        if avg > 0:
            school_scores.append({'name': school.school_name, 'score': avg, 'id': sid})

    school_scores.sort(key=lambda x: x['score'], reverse=True)
    top5 = school_scores[:5]

    return render_template('dashboard_network.html',
        top5=top5,
        top5_json=json.dumps(top5, ensure_ascii=False),
        total_schools=len(school_scores),
        total_surveys=Survey.query.count(),
    )


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
