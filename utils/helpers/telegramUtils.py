from main_classes.Configs import Configs
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from main_classes.Corrector import Corrector

cr = Corrector()
cl = Configs()

def build_keyboards(label, items: list):
    return [
        [KeyboardButton(text=f'{label} {item}')] for item in items
    ]

def build_menu(keyboards):
    return ReplyKeyboardMarkup(
        keyboard=keyboards + [[KeyboardButton(text="⬅️ Back")]],
        resize_keyboard=True
    )

def config_keyboards(uc):
    user_config = uc.get_config()
    all_options = cl.get_options_list()
    all_options = cr.entire_correction(all_options)

    selected_source = cr.correct(user_config['source'])
    selected_voice_model = cr.correct(user_config['voice_model'])

    user_config_display = {
        cr.correct(k): cr.correct(v) for k, v in user_config.items()
    }

    config_keyboards = build_keyboards("Change", [f"{key.title()}: {value}" for key, value in user_config_display.items()])
    other_keyboards = {
        'source': build_keyboards("Source:", all_options['Source']),
        'genre': build_keyboards("Genre:", all_options['source_genres'][selected_source]),
        'language': build_keyboards("Language:", all_options['Language'][selected_voice_model]),
        'prompt_type': build_keyboards("Prompt Type:", all_options['Prompt Type']),
        "voice": build_keyboards("Voice:", all_options['all_voices'][selected_voice_model]),
        'model': build_keyboards("Model:", all_options['Model']),
        "voice_model": build_keyboards("Voice Model:", all_options['Voice Model']),
    }

    config_menu = build_menu(config_keyboards)

    other_menus = {
        name + "_menu": build_menu(keyboards) 
        for name, keyboards in other_keyboards.items()
    }

    main_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Configure Bot ⚙️")],
            [KeyboardButton(text="Get News 📰")],
            [KeyboardButton(text="Subscriptions ⭐")]
        ],
        resize_keyboard=True
    )

    return {
        "main_menu": main_menu,
        "config_menu": config_menu,
        **other_menus # Pattern: [source_menu, genre_menu, language_menu, prompt_type_menu, voice_menu, model_menu, voice_model_menu]
    }