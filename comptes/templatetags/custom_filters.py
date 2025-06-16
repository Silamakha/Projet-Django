from django import template

register = template.Library()

@register.filter
def replace(value, arg):
    """Remplace une sous-chaîne dans la valeur donnée.
    Utilisation : {{ valeur|replace:' ', '-' }}"""
    old, new = arg.split(',')
    return value.replace(old, new)
