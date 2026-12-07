using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.RegularExpressions;
using App.Modules.Catalog;
using App.Modules.Orders;
using Xunit;

namespace App.Tests;

/// <summary>
/// Architecture rules (docs/ARCHITECTURE.md), enforced as tests. Cross-module access to internals
/// is already a compile error (`internal`); these tests guard what the compiler cannot:
/// public surface, the module dependency graph, and domain purity. Each fails if it scans nothing.
/// </summary>
public sealed partial class ArchitectureTests
{
    private const string ModulesPrefix = "App.Modules.";

    // Module assembly -> modules it may reference. Update this AND the module map together.
    private static readonly Dictionary<string, string[]> AllowedModuleReferences = new()
    {
        ["App.Modules.Catalog"] = [],
        ["App.Modules.Orders"] = ["App.Modules.Catalog"],
    };

    private static readonly Assembly[] ModuleAssemblies =
        [typeof(CatalogService).Assembly, typeof(OrdersService).Assembly];

    [Fact]
    public void EveryModuleIsInTheDependencyMap()
    {
        Assert.NotEmpty(ModuleAssemblies);
        foreach (var assembly in ModuleAssemblies)
        {
            Assert.True(AllowedModuleReferences.ContainsKey(assembly.GetName().Name!), $"{assembly.GetName().Name} is missing from the map");
        }
    }

    [Fact]
    public void ModulesReferenceOnlyAllowedModules()
    {
        var violations = ModuleAssemblies
            .SelectMany(a => a.GetReferencedAssemblies()
                .Where(r => r.Name!.StartsWith(ModulesPrefix, StringComparison.Ordinal)
                            && !AllowedModuleReferences[a.GetName().Name!].Contains(r.Name))
                .Select(r => $"{a.GetName().Name} -> {r.Name}"))
            .ToList();
        Assert.Empty(violations);
    }

    [Fact]
    public void PublicTypesLiveOnlyInTheModuleRootNamespace()
    {
        var exported = ModuleAssemblies.SelectMany(a => a.GetExportedTypes()).ToList();
        Assert.NotEmpty(exported);
        var violations = exported
            .Where(t => t.Namespace != t.Assembly.GetName().Name)
            .Select(t => $"{t.FullName} is public; types under Domain/ and Adapters/ must be internal")
            .ToList();
        Assert.Empty(violations);
    }

    [Fact]
    public void DomainCodeIsFreeOfSideEffects()
    {
        var domainFiles = Directory
            .EnumerateFiles(Path.Combine(RepoRoot(), "src", "Modules"), "*.cs", SearchOption.AllDirectories)
            .Where(f => f.Split(Path.DirectorySeparatorChar).Contains("Domain"))
            .ToList();
        Assert.NotEmpty(domainFiles);

        var violations = domainFiles
            .SelectMany(file => File.ReadLines(file).Select((text, i) => (file, line: i + 1, text)))
            .Where(x => ImpureCode().IsMatch(x.text))
            .Select(x => $"{Path.GetFileName(x.file)}:{x.line}: {x.text.Trim()}")
            .ToList();
        Assert.Empty(violations);
    }

    [GeneratedRegex(@"\bSystem\.(IO|Net|Data|Diagnostics\.Process)\b|\bDateTime(Offset)?\.(Now|UtcNow|Today)\b|\bGuid\.NewGuid\b|\bnew Random\b|\bRandom\.Shared\b|\bEnvironment\.\w|\bHttpClient\b")]
    private static partial Regex ImpureCode();

    private static string RepoRoot()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            if (File.Exists(Path.Combine(dir.FullName, "App.slnx")))
            {
                return dir.FullName;
            }
        }

        throw new InvalidOperationException("App.slnx not found above the test output directory");
    }
}
