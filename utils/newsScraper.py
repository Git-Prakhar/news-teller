from main_classes.Configs import Configs
from utils.sites.ndtvscraper import getNDTV
from utils.sites.toiscraper import getTOI

cl = Configs()
allLinks = cl.get_all_source_links()

source_fns = {
    'ndtv': getNDTV,
    'toi': getTOI
}

def get_news(source, genre):
    source = source.lower()
    if source not in source_fns:
        raise ValueError(f"Source {source} not supported.")
    
    return source_fns[source](genre, allLinks)