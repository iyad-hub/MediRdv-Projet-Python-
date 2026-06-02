class NoCacheMiddleware:
    """
    Force le navigateur à toujours revalider les pages HTML auprès du serveur.
    Résout les deux problèmes :
    - Bouton Retour après connexion : le serveur reçoit la requête et redirige
      vers le dashboard puisque l'utilisateur est déjà authentifié.
    - Bouton Retour après déconnexion : le serveur reçoit la requête et redirige
      vers la page de connexion puisque la session est détruite.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if 'text/html' in response.get('Content-Type', ''):
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, private, max-age=0'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        return response
