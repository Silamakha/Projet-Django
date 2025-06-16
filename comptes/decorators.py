from django.contrib.auth.decorators import user_passes_test

def client_required(view_func):
    return user_passes_test(lambda u: u.is_authenticated and u.role == 'client')(view_func)

def gestionnaire_required(view_func):
    return user_passes_test(lambda u: u.is_authenticated and u.role == 'gestionnaire')(view_func)
