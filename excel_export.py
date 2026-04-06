import os
import logging
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import Session, Participant
from tasks.models import ParticipantScore, TaskSubmission, Task
from config import ADMIN_IDS

logger = logging.getLogger(__name__)

REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

PURPOSE_NAMES = {
    'networking': 'Нетворкинг', 'companies': 'Знакомство с компаниями',
    'job_search': 'Поиск работы', 'practice': 'Практика от экспертов',
    'orientation': 'Профориентация', 'discussion': 'Обсуждение вопросов', 'other': 'Другое'
}

SOURCE_NAMES = {
    'aiesec': 'AIESEC в России', 'friend': 'Рассказал друг',
    'tg_channel': 'ТГ-канал форума', 'vk_group': 'Группа ВК форума',
    'publication': 'Публикация в канале', 'university': 'Университетские каналы',
    'ambassador': 'Амбассадоры', 'other': 'Другое'
}

LANGUAGE_NAMES = {'ru': 'Русский', 'en': 'English', 'tt': 'Татарча'}


async def export_to_excel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    await query.edit_message_text("🔄 Генерирую Excel файл, подождите...")

    db = Session()
    try:
        participants = db.query(Participant).order_by(Participant.registered_at).all()
        if not participants:
            await query.edit_message_text("❌ Нет данных для экспорта")
            return

        scores = {s.participant_id: s for s in db.query(ParticipantScore).all()}

        submissions = db.query(TaskSubmission).all()
        submissions_by_user = {}
        for sub in submissions:
            if sub.participant_id not in submissions_by_user:
                submissions_by_user[sub.participant_id] = {'total': 0, 'accepted': 0, 'pending': 0}
            submissions_by_user[sub.participant_id]['total'] += 1
            if sub.is_correct is True:
                submissions_by_user[sub.participant_id]['accepted'] += 1
            elif sub.is_correct is None:
                submissions_by_user[sub.participant_id]['pending'] += 1

        wb = openpyxl.Workbook()
        ws_main = wb.active
        ws_main.title = "Участники форума"

        main_headers = [
            'ID', 'User ID', 'Username', 'ФИО', 'Дата рождения', 'Телефон',
            'Email', 'Город', 'Место учёбы/работы', 'Опыт работы',
            'Цель участия', 'Ожидания', 'Источник', 'Другой источник',
            'Язык', 'Дата регистрации', 'Последняя активность',
            'Всего баллов', 'Выполнено заданий', 'Ожидает проверки'
        ]

        for col, header in enumerate(main_headers, 1):
            cell = ws_main.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)
            cell.alignment = Alignment(horizontal='center')

        for row, p in enumerate(participants, 2):
            score = scores.get(p.user_id)
            user_subs = submissions_by_user.get(p.user_id, {'total': 0, 'accepted': 0, 'pending': 0})
            ws_main.cell(row=row, column=1, value=p.id)
            ws_main.cell(row=row, column=2, value=p.user_id)
            ws_main.cell(row=row, column=3, value=p.username or '')
            ws_main.cell(row=row, column=4, value=p.full_name)
            ws_main.cell(row=row, column=5, value=p.birth_date)
            ws_main.cell(row=row, column=6, value=p.phone)
            ws_main.cell(row=row, column=7, value=p.email)
            ws_main.cell(row=row, column=8, value=p.city)
            ws_main.cell(row=row, column=9, value=p.work_place)
            ws_main.cell(row=row, column=10, value=p.experience)
            ws_main.cell(row=row, column=11, value=PURPOSE_NAMES.get(p.purpose, p.purpose))
            ws_main.cell(row=row, column=12, value=p.expectations)
            ws_main.cell(row=row, column=13, value=SOURCE_NAMES.get(p.source, p.source))
            ws_main.cell(row=row, column=14, value=p.source_other or '')
            ws_main.cell(row=row, column=15, value=LANGUAGE_NAMES.get(p.language, p.language or 'Русский'))
            ws_main.cell(row=row, column=16,
                         value=p.registered_at.strftime('%d.%m.%Y %H:%M') if p.registered_at else '')
            ws_main.cell(row=row, column=17,
                         value=p.last_activity.strftime('%d.%m.%Y %H:%M') if p.last_activity else '')
            ws_main.cell(row=row, column=18, value=score.total_points if score else 0)
            ws_main.cell(row=row, column=19, value=user_subs['accepted'])
            ws_main.cell(row=row, column=20, value=user_subs['pending'])

        ws_scores = wb.create_sheet("Баллы")
        score_headers = ['ID участника', 'ФИО', 'Всего баллов', 'Выполнено заданий', 'Средний балл за задание',
                         'Последнее обновление']
        for col, header in enumerate(score_headers, 1):
            cell = ws_scores.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="4CAF50", end_color="4CAF50", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)

        row = 2
        for score in db.query(ParticipantScore).order_by(ParticipantScore.total_points.desc()).all():
            avg = score.total_points / score.tasks_completed if score.tasks_completed > 0 else 0
            ws_scores.cell(row=row, column=1, value=score.participant_id)
            ws_scores.cell(row=row, column=2, value=score.participant_name)
            ws_scores.cell(row=row, column=3, value=score.total_points)
            ws_scores.cell(row=row, column=4, value=score.tasks_completed)
            ws_scores.cell(row=row, column=5, value=round(avg, 2))
            ws_scores.cell(row=row, column=6, value=score.last_updated.strftime('%d.%m.%Y %H:%M'))
            row += 1

        ws_submissions = wb.create_sheet("Ответы на задания")
        submission_headers = ['ID ответа', 'ID задания', 'Название задания', 'ID участника', 'ФИО участника', 'Ответ',
                              'Есть файл', 'Дата отправки', 'Проверено', 'Начислено баллов', 'Кто проверил',
                              'Дата проверки']
        for col, header in enumerate(submission_headers, 1):
            cell = ws_submissions.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)

        submissions = db.query(TaskSubmission).order_by(TaskSubmission.submitted_at.desc()).all()
        row = 2
        for sub in submissions:
            task = db.query(Task).filter_by(id=sub.task_id).first()
            ws_submissions.cell(row=row, column=1, value=sub.id)
            ws_submissions.cell(row=row, column=2, value=sub.task_id)
            ws_submissions.cell(row=row, column=3, value=task.title if task else '')
            ws_submissions.cell(row=row, column=4, value=sub.participant_id)
            ws_submissions.cell(row=row, column=5, value=sub.participant_name)
            ws_submissions.cell(row=row, column=6, value=sub.answer_text)
            ws_submissions.cell(row=row, column=7, value='Да' if sub.file_id else 'Нет')
            ws_submissions.cell(row=row, column=8, value=sub.submitted_at.strftime('%d.%m.%Y %H:%M'))
            ws_submissions.cell(row=row, column=9, value='Да' if sub.is_correct is not None else 'Нет')
            ws_submissions.cell(row=row, column=10, value=sub.points_awarded)
            ws_submissions.cell(row=row, column=11, value=sub.reviewed_by if sub.reviewed_by else '')
            ws_submissions.cell(row=row, column=12,
                                value=sub.reviewed_at.strftime('%d.%m.%Y %H:%M') if sub.reviewed_at else '')
            row += 1

        for ws in [ws_main, ws_scores, ws_submissions]:
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"participants_report_{timestamp}.xlsx"
        filepath = os.path.join(REPORTS_DIR, filename)
        wb.save(filepath)

        with open(filepath, 'rb') as f:
            await context.bot.send_document(
                chat_id=update.effective_user.id,
                document=f,
                filename=filename,
                caption=f"📊 Отчет по участникам от {datetime.now().strftime('%d.%m.%Y %H:%M')}\n👥 Всего участников: {len(participants)}"
            )
        os.remove(filepath)
        await query.edit_message_text("✅ Excel файл создан и отправлен!")
    except Exception as e:
        logger.error(f"Ошибка экспорта: {e}", exc_info=True)
        await query.edit_message_text(f"❌ Ошибка: {str(e)[:100]}")
    finally:
        db.close()