"""VidyaVoice question generators — collects all chapters of all subjects."""
from . import maths, science, hindi, english, reasoning, activity

SUBJECTS = [
    {"key": "ganit", "name": "गणित", "name_en": "Maths", "icon": "➕", "color": "#1D9E75", "sort": 1},
    {"key": "vigyan", "name": "विज्ञान / EVS", "name_en": "Science", "icon": "🔬", "color": "#185FA5", "sort": 2},
    {"key": "hindi", "name": "हिंदी", "name_en": "Hindi", "icon": "📖", "color": "#993C1D", "sort": 3},
    {"key": "english", "name": "English", "name_en": "English", "icon": "🔤", "color": "#534AB7", "sort": 4},
    {"key": "tark", "name": "तर्कशक्ति", "name_en": "Reasoning", "icon": "🧠", "color": "#B7791F", "sort": 5},
    {"key": "gatividhi", "name": "गतिविधि / GK", "name_en": "Activity & GK", "icon": "🎨", "color": "#C2185B", "sort": 6},
]

ALL_CHAPTERS = (maths.CHAPTERS + science.CHAPTERS + hindi.CHAPTERS + english.CHAPTERS
                + reasoning.CHAPTERS + activity.CHAPTERS)
