import json
from pathlib import Path
from main_classes.Configs import Configs

class UserConfig:
    def __init__(self, uc_path=None, ud_path=None):
        try:
            uc_path = Path(__file__).parent.parent / "data" / "userConfig.json" if uc_path is None else Path(uc_path)
            ud_path = Path(__file__).parent.parent / "data" / "userData.json" if ud_path is None else Path(ud_path)
            if not uc_path.exists() or not ud_path.exists():
                raise FileNotFoundError(f"User config file not found at {uc_path}")
            self.file_path = uc_path
            self.user_data_path = ud_path
        except Exception as e:
            raise e

    def connect_chat(self, chatid):
        self.chatid = chatid
        self.load_config()

    def is_connected(self):
        return hasattr(self, 'chatid') and self.chatid is not None

    def load_config(self):
        try:
            with open(self.file_path, "r") as f:
                data = json.load(f)
                if str(self.chatid) in data:
                    self.config = data[str(self.chatid)]
                else:
                    self.create_new_config()
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading config: {e}")
            raise e
    
    def create_new_config(self):
        self.config = {
            "source": "ndtv",
            "genre": "latest",
            "language": "en",
            "prompt_type": "simple",
            "voice_model": "kokoro",
            "voice": "af_heart",
            "caption": "Today's Voice News :",
            "model": "gemini-2.5-flash"
        }
        self.save_config()

    def save_config(self):
        try:
            with open(self.file_path, "r") as f:
                data = json.load(f)
            data[str(self.chatid)] = self.config
            with open(self.file_path, "w") as f:
                json.dump(data, f, indent=4)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error saving config: {e}")
            raise e
        
    def get_config(self):
        return self.config
    
    def update_config(self, key, value):
        if key in self.config:
            all_options = Configs().get_options_list()
            available_genre_options = all_options["source_genres"].get(self.config["source"], [])
            available_language_options = all_options["language"].get(self.config["voice_model"], [])
            all_options.pop("source_genres", None)
            print(available_language_options)
            if key == "language" and value not in available_language_options:
                raise ValueError(f"Invalid language '{value}' for voice model '{self.config['voice_model']}'. Available languages: {available_language_options}")
            elif key == "genre" and value not in available_genre_options:
                raise ValueError(f"Invalid genre '{value}' for source '{self.config['source']}'. Available genres: {available_genre_options}")
            elif key in all_options and value not in all_options[key] and key not in ["genre", "language"]:
                raise ValueError(f"Invalid value '{value}' for key '{key}'. Available options: {all_options[key]}")
            
            
            self.config[key] = value
            self.save_config()
        else:
            raise KeyError(f"Config key '{key}' not found.")
        
    def update_user_data(self, audio_path: Path, audio_caption):
        try:
            with open(self.user_data_path, "r") as f:
                data = json.load(f)
            if str(self.chatid) not in data:
                data[str(self.chatid)] = {}
            data[str(self.chatid)]["prev"] = {
                "audio_path": str(audio_path),
                "caption": audio_caption,
                "config": self.config
            }
            with open(self.user_data_path, "w") as f:
                json.dump(data, f, indent=4)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error updating user data: {e}")
            raise e
        
    def get_prev_caption(self):
        try:
            with open(self.user_data_path, "r") as f:
                data = json.load(f)
            if str(self.chatid) in data and "prev" in data[str(self.chatid)]:
                return data[str(self.chatid)]["prev"].get("caption", "")
            return ""
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error retrieving previous caption: {e}")
            raise e