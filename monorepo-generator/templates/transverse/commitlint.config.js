module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [
      2,
      'always',
      [
        'feat',     // Nouvelle fonctionnalité
        'fix',      // Correction de bug
        'docs',     // Documentation
        'style',    // Formatage, points-virgules, etc. (pas de changement de code)
        'refactor', // Refactorisation du code
        'perf',     // Amélioration des performances
        'test',     // Ajout ou correction de tests
        'build',    // Changements système de build ou dépendances
        'ci',       // Intégration continue
        'chore',    // Tâches courantes de maintenance
        'revert',   // Annulation d'un commit précédent
      ],
    ],
    'subject-case': [2, 'never', ['sentence-case', 'start-case', 'pascal-case', 'upper-case']],
    'subject-empty': [2, 'never'],
    'type-empty': [2, 'never'],
  },
};
