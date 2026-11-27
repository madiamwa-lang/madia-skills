# Référence Stack : Java (Spring Boot / Maven)

## Architecture & Qualité
- **Structure** : Architecture Hexagonale (`domain/`, `application/`, `infrastructure/`, `interfaces/web/`).
- **JDK & Build** : JDK 21 LTS + Maven Wrapper (`./mvnw`).
- **Tests d'architecture** : `ArchUnitTest.java` (`templates/java/ArchUnitTest.java`) obligatoire dans `src/test/java/.../architecture/`.
- **Format & Style** : Spotless (Google Java Format) + Checkstyle (`templates/java/checkstyle.xml`).
- **Analyse statique** : SpotBugs (+ FindSecBugs), PMD, Error Prone.
- **Couverture** : JaCoCo avec seuil bloquant ≥ 75 % (`jacoco.xml` pour SonarQube).
- **Sécurité** : OWASP Dependency-Check (`0` CVE High/Critical).
- **SonarQube** : `templates/java/sonar-project.properties` + snippets Maven `templates/java/pom-quality-snippets.xml`.
