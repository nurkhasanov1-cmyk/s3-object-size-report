param(
    [Parameter(Mandatory = $true)]
    [string]$AccessKeyId,

    [Parameter(Mandatory = $true)]
    [string]$SecretAccessKey,

    [Parameter(Mandatory = $true)]
    [string]$Bucket,

    [Parameter(Mandatory = $true)]
    [string]$OutputCsvPath,

    [string]$Prefix = "",

    [ValidateSet("asc", "desc")]
    [string]$SortOrder = "desc",

    [string]$EndpointUrl = "https://storage.yandexcloud.net",

    [string]$Region = "ru-central1"
)

$py = "python"
$script = Join-Path $PSScriptRoot "yandex_s3_export.py"


# Собираем аргументы так, чтобы при пустом Prefix не передавать `--prefix` без значения.
$argsList = @(
    "--access-key-id", $AccessKeyId,
    "--secret-access-key", $SecretAccessKey,
    "--bucket", $Bucket,
    "--output", $OutputCsvPath
)

if ($Prefix -and $Prefix.Length -gt 0) {
    $argsList += @("--prefix", $Prefix)
}

$argsList += @(
    "--sort-order", $SortOrder,
    "--endpoint-url", $EndpointUrl,
    "--region", $Region
)

& $py $script @argsList

