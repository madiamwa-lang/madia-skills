package {{BASE_PACKAGE}}.architecture;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.ArchRule;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

/**
 * Tests d'architecture garantissant le respect des principes Hexagonaux / Clean Architecture.
 */
public class ArchitectureTest {

    private static JavaClasses importedClasses;

    @BeforeAll
    public static void setUp() {
        importedClasses = new ClassFileImporter().importPackages("{{BASE_PACKAGE}}");
    }

    @Test
    @DisplayName("Le domaine métier ne doit dépendre d'aucun framework externe ni de la couche infrastructure")
    public void domainShouldNotDependOnInfrastructureOrFramework() {
        ArchRule rule = noClasses().that().resideInAPackage("..domain..")
                .should().dependOnClassesThat().resideInAnyPackage(
                        "..infrastructure..",
                        "..interfaces..",
                        "..adapters..",
                        "..application..",
                        "org.springframework.."
                );
        rule.check(importedClasses);
    }

    @Test
    @DisplayName("La couche application ne doit pas dépendre de l'infrastructure ni des contrôleurs web")
    public void applicationShouldNotDependOnInfrastructure() {
        ArchRule rule = noClasses().that().resideInAPackage("..application..")
                .should().dependOnClassesThat().resideInAnyPackage(
                        "..infrastructure..",
                        "..interfaces.web.."
                );
        rule.check(importedClasses);
    }

    @Test
    @DisplayName("Les contrôleurs REST doivent uniquement résider dans la couche d'interface / web")
    public void controllersShouldResideInWebLayer() {
        ArchRule rule = classes().that().areAnnotatedWith("org.springframework.web.bind.annotation.RestController")
                .should().resideInAPackage("..interfaces.web..");
        rule.check(importedClasses);
    }
}
