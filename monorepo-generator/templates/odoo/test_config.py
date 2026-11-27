# Configuration et utilitaires pour l'exécution des tests Odoo 16
import os
import unittest

def is_odoo_environment():
    """Détecte si l'environnement d'exécution dispose d'Odoo 16."""
    try:
        import odoo
        return True
    except ImportError:
        return False

# Base de test commune pour les tests sans ORM Odoo (Tests unitaires purs du domain)
class DomainTestCase(unittest.TestCase):
    """Permet d'exécuter les tests du domain hexagonal sans nécessiter de conteneur Odoo."""
    pass
