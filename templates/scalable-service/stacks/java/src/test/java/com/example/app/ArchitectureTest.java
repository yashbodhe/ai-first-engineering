package com.example.app;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.tngtech.archunit.core.domain.Dependency;
import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

/**
 * Architecture rules (docs/ARCHITECTURE.md), enforced as tests.
 *
 * <p>1. Other code may use a module only through its root package; {@code domain} and {@code adapters}
 * subpackages are internal. 2. Modules depend only on the modules listed in {@link #ALLOWED}.
 * 3. Domain code is free of I/O, clock, randomness, and environment access. Every rule fails if it
 * scans nothing.
 */
class ArchitectureTest {
    private static final String MODULES = "com.example.app.modules";
    private static final Pattern MODULE_OF = Pattern.compile("^" + Pattern.quote(MODULES) + "\\.(\\w+)(\\.(\\w+))?");

    /** Module -> modules it may depend on. Update this AND the module map together. */
    private static final Map<String, Set<String>> ALLOWED = Map.of(
            "catalog", Set.of(),
            "orders", Set.of("catalog"));

    private static final JavaClasses CLASSES = new ClassFileImporter()
            .withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS)
            .importPackages("com.example.app");

    private static Optional<String> moduleOf(JavaClass javaClass) {
        Matcher m = MODULE_OF.matcher(javaClass.getPackageName());
        return m.find() ? Optional.of(m.group(1)) : Optional.empty();
    }

    private static boolean isInternal(JavaClass javaClass) {
        Matcher m = MODULE_OF.matcher(javaClass.getPackageName());
        return m.find() && ("domain".equals(m.group(3)) || "adapters".equals(m.group(3)));
    }

    @Test
    void everyModuleIsInTheDependencyMap() {
        Set<String> found = new TreeSet<>();
        CLASSES.forEach(c -> moduleOf(c).ifPresent(found::add));
        assertFalse(found.isEmpty(), "no modules found under " + MODULES + ": check the package");
        assertEquals(new TreeSet<>(ALLOWED.keySet()), found, "ALLOWED must list exactly the modules that exist");
    }

    @Test
    void modulesUseEachOtherOnlyThroughTheirRootPackage() {
        List<String> violations = new ArrayList<>();
        for (JavaClass origin : CLASSES) {
            Optional<String> from = moduleOf(origin);
            for (Dependency dependency : origin.getDirectDependenciesFromSelf()) {
                JavaClass target = dependency.getTargetClass();
                Optional<String> to = moduleOf(target);
                if (to.isEmpty() || to.equals(from)) {
                    continue;
                }
                if (isInternal(target)) {
                    violations.add(dependency.getDescription());
                } else if (from.isPresent() && !ALLOWED.get(from.get()).contains(to.get())) {
                    violations.add(from.get() + " -> " + to.get() + " is not allowed: " + dependency.getDescription());
                }
            }
        }
        assertTrue(violations.isEmpty(), String.join("\n", violations));
    }

    @Test
    void domainCodeIsFreeOfSideEffects() {
        noClasses().that().resideInAPackage(MODULES + ".*.domain..")
                .should().dependOnClassesThat().resideInAnyPackage("java.io..", "java.net..", "java.nio..", "java.sql..")
                .orShould().dependOnClassesThat().areAssignableTo(Random.class)
                .orShould().callMethod(System.class, "currentTimeMillis")
                .orShould().callMethod(System.class, "nanoTime")
                .orShould().callMethod(System.class, "getenv", String.class)
                .orShould().callMethod(Instant.class, "now")
                .orShould().callMethod(LocalDateTime.class, "now")
                .orShould().callMethod(LocalDate.class, "now")
                .orShould().callMethod(UUID.class, "randomUUID")
                .because("domain code must stay pure; inject I/O, clock, IDs, and randomness")
                .check(CLASSES);
    }
}
