"""Who wears what in the story scenes (wear_story.py draws it)."""
from draw import V1

CH, J = V1.CH, V1.J
EXTRA = [
    # Dot in her good coat, back from supper at the tower (ah_m50): only the quiet poses
    dict({k: v for k, v in V1.CHAR_BY_ID['dot'].items() if k != 'apron'}, id='dot_coat', jacket=J('#8a4a6e', kind='y_good')),
]
