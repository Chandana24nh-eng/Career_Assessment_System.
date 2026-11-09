# Initialize routes package

from . import categories_api
from . import jobroles_api
from . import skills_api
from . import questions_api
from . import submit_api
from . import analysis_api
from . import recommendation_api
from . import chatbot_api
from . import auth_api
from . import coding_tasks_api
from . import soft_skills_api
from . import hr_api

__all__ = [
    'categories_api',
    'jobroles_api',
    'skills_api',
    'questions_api',
    'submit_api',
    'analysis_api',
    'recommendation_api',
    'chatbot_api',
    'auth_api',
    'coding_tasks_api',
    'soft_skills_api',
    'hr_api'
]