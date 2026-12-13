#requires -Version 5.1
# From the repository root, run powershell.exe -NoProfile -File .\nt8\verify_compile.ps1
# Use -NinjaTraderBin for a nonstandard installation. No NinjaTrader process or deployment is needed.
[CmdletBinding()]
param([string]$NinjaTraderBin = (Join-Path $env:ProgramFiles 'NinjaTrader 8\bin'))

$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -ne 'Desktop') {
    # Compile against the .NET Framework used by NT8, even when called from PowerShell 7.
    & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File $PSCommandPath -NinjaTraderBin $NinjaTraderBin
    exit $LASTEXITCODE
}

$source = Join-Path $PSScriptRoot 'RTL_GG_Independent.cs'
$framework = [Runtime.InteropServices.RuntimeEnvironment]::GetRuntimeDirectory()
$assemblies = @(
    'mscorlib', 'System', 'System.Core', 'System.ComponentModel.DataAnnotations',
    'System.Xml', 'System.Xaml', 'WPF\WindowsBase', 'WPF\PresentationCore', 'WPF\PresentationFramework'
) | ForEach-Object { Join-Path $framework "$_.dll" }
# The backup assembly supplies the stock Strategy base without loading user strategies.
$assemblies += @(
    'NinjaTrader.Core', 'NinjaTrader.Gui', 'Custom\Backup\NinjaTrader.Custom',
    'SharpDX', 'SharpDX.Direct2D1'
) | ForEach-Object { Join-Path $NinjaTraderBin "$_.dll" }

# Resolve the compiler's dependencies from the same installation.
$resolver = [System.ResolveEventHandler] {
    param($sender, $eventArgs)
    $name = [Reflection.AssemblyName]::new($eventArgs.Name).Name
    $path = Join-Path $NinjaTraderBin "$name.dll"
    if ([IO.File]::Exists($path)) { return [Reflection.Assembly]::LoadFrom($path) }
    return $null
}.GetNewClosure()
[AppDomain]::CurrentDomain.add_AssemblyResolve($resolver)
$buffer = [IO.MemoryStream]::new()
try {
    foreach ($dll in 'Microsoft.CodeAnalysis.dll', 'Microsoft.CodeAnalysis.CSharp.dll') {
        [void][Reflection.Assembly]::LoadFrom((Join-Path $NinjaTraderBin $dll))
    }
    $references = [Microsoft.CodeAnalysis.MetadataReference[]]@(
        foreach ($path in $assemblies) {
            [Microsoft.CodeAnalysis.MetadataReference]::CreateFromFile($path)
        }
    )
    $tree = [Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]::ParseText(
        [IO.File]::ReadAllText($source), [Microsoft.CodeAnalysis.CSharp.CSharpParseOptions]::Default, $source)
    $options = [Microsoft.CodeAnalysis.CSharp.CSharpCompilationOptions]::new(
        [Microsoft.CodeAnalysis.OutputKind]::DynamicallyLinkedLibrary)
    $compilation = [Microsoft.CodeAnalysis.CSharp.CSharpCompilation]::Create(
        'RTL_GG_CompileCheck', [Microsoft.CodeAnalysis.SyntaxTree[]]@($tree), $references, $options)
    $result = $compilation.Emit($buffer)
    $warnings = @($result.Diagnostics | Where-Object Severity -eq 'Warning')
    $errors = @($result.Diagnostics | Where-Object Severity -eq 'Error')
    # Stock NT8 assemblies can repeat the same framework version warning many times.
    $bindings = @($warnings | Where-Object { $_.Id -in 'CS1701', 'CS1702' })
    $bindings | Group-Object { $_.ToString() } | ForEach-Object { Write-Output "$($_.Name) (x$($_.Count))" }
    $other = @($warnings | Where-Object { $_.Id -notin 'CS1701', 'CS1702' })
    foreach ($issue in $other + $errors) { Write-Output $issue.ToString() }
    Write-Output "RTL_GG_Independent.cs (in memory) | Errors $($errors.Count) | Warnings $($other.Count) | Reference binding warnings $($bindings.Count)"
} finally {
    $buffer.Dispose()
    [AppDomain]::CurrentDomain.remove_AssemblyResolve($resolver)
}
if (-not $result.Success) { exit 1 }
