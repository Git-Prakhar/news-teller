from pathlib import Path
import json

# If there is an error in not getting the updated config then call the load_config methods to all the methods

class Configs:
    def __init__(self, config_path=None):
        try:
            if config_path is None:
                config_path = Path(__file__).parent.parent / "data" / "config.json"
            self.config_path = config_path
            self.load_config()
        except Exception as e:
            raise ValueError(f"Invalid config path: {e}")

    def load_config(self):
        try:
            with open(self.config_path, 'r') as file:
                self.config = json.load(file)
        except Exception as e:
            raise ValueError(f"Error loading config file: {e}")
        
    def get_config(self):
        return self.config
    
    def get_all_source_links(self):
        try:
            all_links = {}
            for source in self.config.get("source", {}):
                all_links[source] = self.config["source"][source].get("links", {})
            return all_links
        except Exception as e:
            raise ValueError(f"Error retrieving source links: {e}")
        
    def get_options_list(self):
        try:
            options = {
                "source": list(self.config.get("source", {}).keys()),
                "source_genres": {
                    source: self.config["source"][source].get("genre", [])
                    for source in self.config.get("source", {})
                },
                "language": self.config.get("language", {}),
                "prompt_type": self.config.get("prompt_type", []),
                "voice_model": list(self.config.get("voice", {}).keys()),
                "all_voices": self.config.get("voice", {}),
                "model": self.config.get("model", [])
            }
            return options
        except Exception as e:
            raise ValueError(f"Error retrieving options list: {e}")
        
    def create_config_other(self, config_heading, config_name, display_name, corrector_path = None):
        try:
            # Validations
            if config_heading not in self.config:
                raise ValueError("Configuration heading does not exist in config file.")
            if config_name in self.config[config_heading]:
                raise ValueError("Configuration name already exists in config file.")
            if config_heading in ["source"]:
                raise ValueError("Use create_config_source method for adding new sources.")
            
            # Telegram Display Part
            corrector_path = Path(__file__).parent.parent / "data" / "corrector.json" if corrector_path is None else corrector_path
            if not corrector_path.exists():
                raise FileNotFoundError("Corrector file not found.")
            with open(corrector_path, 'r') as file:
                corrector_data = json.load(file)
            if config_name in corrector_data:
                raise ValueError("Configuration name already exists in corrector file.")
            corrector_data[config_name] = display_name
            with open(corrector_path, 'w') as file:
                json.dump(corrector_data, file, indent=4)

            # Main Config Part
            self.load_config()

            
            
            self.config[config_heading].append(config_name)
            with open(self.config_path, 'w') as file:
                json.dump(self.config, file, indent=4)
            return True
        except Exception as e:
            raise ValueError(f"Error creating new configuration: {e}")
        
    def create_config_source(self, source_name : str, source_display_name: str, genre_list: list, genre_display_name_dict: dict, links_dict: dict, corrector_path=None):
        try:
            # Validations
            if self.config['source'].get(source_name):
                raise ValueError("Source name already exists in config file.")
            
            # Telegram Display Part
            corrector_path = Path(__file__).parent.parent / "data" / "corrector.json" if corrector_path is None else corrector_path
            if not corrector_path.exists():
                raise FileNotFoundError("Corrector file not found.")
            with open(corrector_path, 'r') as file:
                corrector_data = json.load(file)
            if source_name not in corrector_data:
                corrector_data[source_name] = source_display_name
            for genre in genre_list:
                if genre not in corrector_data:
                    if genre not in genre_display_name_dict:
                        raise ValueError(f"Display name for genre '{genre}' not provided.")
                    corrector_data[genre] = genre_display_name_dict[genre]

            with open(corrector_path, 'w') as file:
                json.dump(corrector_data, file, indent=4)

            # Main Config Part
            self.load_config()
            for genre in genre_list:
                if genre not in links_dict:
                    raise ValueError(f"Link for genre '{genre}' not provided in links_dict.")
                
            for keys in links_dict.keys():
                if keys not in genre_list:
                    raise ValueError(f"Genre '{keys}' in links_dict not found in genre_list.")
                
            self.config['source'][source_name] = {
                "genre": genre_list,
                "links": links_dict
            }

            with open(self.config_path, 'w') as file:
                json.dump(self.config, file, indent=4)
            return True
        except Exception as e:
            raise ValueError(f"Error creating new source configuration: {e}")