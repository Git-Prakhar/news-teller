import json
from pathlib import Path

class Corrector:
    def __init__(self, file_path=None):
        try:
            file_path = Path(__file__).parent.parent / "data" / "corrector.json" if file_path is None else Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"File {file_path} does not exist. Can't Display for Telegram")
            self.file_path = Path(file_path)
            self.load_json()
        except Exception as e:
            print(f"Error initializing Corrector: {e}")
            raise e

    def load_json(self):
        try:
            with open(self.file_path, "r") as f:
                self.corrections = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading JSON: {e}")
            self.corrections = {}
            raise e
        
    def save_json(self):
        try:
            with open(self.file_path, "w") as f:
                json.dump(self.corrections, f, indent=4)
        except IOError as e:
            print(f"Error saving JSON: {e}")
            raise e

    def get_corrections(self):
        self.load_json()
        return self.corrections

    def correct(self, text):
        self.load_json()
        return self.corrections.get(text, text)
    
    def reverse_correct(self, text):
        self.load_json()
        reverse_corrections = {v: k for k, v in self.corrections.items()}
        return reverse_corrections.get(text, text)
    
    def entire_correction(self, config):
        try:
            self.load_json()
            new_config = {}
            for key, value in config.items():
                if key == "source_genres" or key == "all_voices" or key == "language":
                    new_config[self.correct(key)] = {
                        self.correct(source): [self.correct(genre) for genre in genres]
                        for source, genres in value.items()
                    }
                else:
                    new_config[self.correct(key)] = [self.correct(item) for item in value]
            return new_config
        except Exception as e:
            print(f"Error in entire_correction: {e}")
            raise e

    def add_correction(self, key, value):
        if key not in self.corrections:
            self.corrections[key] = value
            self.save_json()
        else:
            raise ValueError("Correction already exists.")

    def remove_correction(self, key):
        if key in self.corrections:
            del self.corrections[key]
            self.save_json()
        else:
            raise ValueError("Correction does not exist.")

    def update_correction(self, key, value):
        if key in self.corrections:
            self.corrections[key] = value
            self.save_json()
        else:
            raise ValueError("Correction does not exist.")