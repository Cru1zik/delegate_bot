from telegram import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from languages import lang_manager

def get_start_keyboard(lang='ru'):
    """Начальное меню (после выбора языка)"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('register_btn', lang))],
        [KeyboardButton(lang_manager.get_text('about_forum_btn', lang))],
        [KeyboardButton(lang_manager.get_text('ask_question_btn', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_main_keyboard(is_admin=False, lang='ru'):
    """Полное меню (после одобрения)"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('menu_my_profile', lang))],
        [KeyboardButton(lang_manager.get_text('menu_tasks', lang))],
        #[KeyboardButton(lang_manager.get_text('menu_language', lang))],
        [KeyboardButton(lang_manager.get_text('menu_broadcasts', lang))]
    ]
    if is_admin:
        keyboard.append([KeyboardButton(lang_manager.get_text('menu_admin_panel', lang))])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_limited_keyboard(lang='ru'):
    """Ограниченная клавиатура для ожидающих одобрения"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('menu_my_profile', lang))],
        #[KeyboardButton(lang_manager.get_text('menu_language', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_cancel_keyboard(lang='ru'):
    """Клавиатура с отменой"""
    keyboard = [[KeyboardButton(lang_manager.get_text('button_cancel', lang))]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_contact_keyboard(lang='ru'):
    """Клавиатура с кнопкой для отправки контакта"""
    contact_button = KeyboardButton(
        lang_manager.get_text('button_send_contact', lang),
        request_contact=True
    )
    cancel_button = KeyboardButton(lang_manager.get_text('button_cancel', lang))
    keyboard = [[contact_button], [cancel_button]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)


def get_language_keyboard():
    """Клавиатура выбора языка"""
    keyboard = [
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🇹🇷 Татарча", callback_data="lang_tt")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_purpose_keyboard(lang='ru'):
    """Клавиатура для выбора цели участия"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('purpose_networking', lang))],
        [KeyboardButton(lang_manager.get_text('purpose_companies', lang))],
        [KeyboardButton(lang_manager.get_text('purpose_job_search', lang))],
        [KeyboardButton(lang_manager.get_text('purpose_practice', lang))],
        [KeyboardButton(lang_manager.get_text('purpose_orientation', lang))],
        [KeyboardButton(lang_manager.get_text('purpose_discussion', lang))],
        [KeyboardButton(lang_manager.get_text('button_cancel', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_source_keyboard(lang='ru'):
    """Клавиатура для выбора источника информации"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('source_aiesec', lang))],
        [KeyboardButton(lang_manager.get_text('source_friend', lang))],
        [KeyboardButton(lang_manager.get_text('source_tg_channel', lang))],
        [KeyboardButton(lang_manager.get_text('source_vk_group', lang))],
        [KeyboardButton(lang_manager.get_text('source_publication', lang))],
        [KeyboardButton(lang_manager.get_text('source_university', lang))],
        [KeyboardButton(lang_manager.get_text('source_ambassador', lang))],
        [KeyboardButton(lang_manager.get_text('source_other', lang))],
        [KeyboardButton(lang_manager.get_text('button_cancel', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_admin_keyboard(lang='ru'):
    """Админ панель"""
    keyboard = [
        [InlineKeyboardButton(lang_manager.get_text('admin_participants', lang), callback_data="admin_participants")],
        [InlineKeyboardButton(lang_manager.get_text('admin_activity', lang), callback_data="admin_activity")],
        [InlineKeyboardButton(lang_manager.get_text('moderation_menu', lang), callback_data="moderation_menu")],
        [InlineKeyboardButton(lang_manager.get_text('tasks_admin_menu', lang), callback_data="tasks_admin_menu")],
        [InlineKeyboardButton(lang_manager.get_text('admin_stats', lang), callback_data="admin_stats")],
        [InlineKeyboardButton(lang_manager.get_text('admin_export', lang), callback_data="admin_export")],
        [InlineKeyboardButton(lang_manager.get_text('admin_delete', lang), callback_data="admin_delete_menu")],
        [InlineKeyboardButton(lang_manager.get_text('admin_bot_control', lang), callback_data="admin_bot_control")],
        [InlineKeyboardButton(lang_manager.get_text('button_back', lang), callback_data="admin_back")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_work_place_keyboard(lang='ru'):
    """Клавиатура для выбора места работы/учёбы"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('work_place_study', lang))],
        [KeyboardButton(lang_manager.get_text('work_place_work', lang))],
        [KeyboardButton(lang_manager.get_text('work_place_both', lang))],
        [KeyboardButton(lang_manager.get_text('button_cancel', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_share_email_keyboard(lang='ru'):
    """Клавиатура для отправки email"""
    keyboard = [
        [KeyboardButton(lang_manager.get_text('share_email_btn', lang))],
        [KeyboardButton(lang_manager.get_text('button_cancel', lang))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_participant_chat_keyboard(lang='ru'):
    """Клавиатура на беседу участников"""
    keyboard = [[InlineKeyboardButton(
        lang_manager.get_text('participant_chat_btn', lang),
        url="ссыыылочка"  # Замените на реальную ссылку
    )]]
    return InlineKeyboardMarkup(keyboard)