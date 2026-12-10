# Inspects the Git index. Stage the intended commit before running locally.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$files = @(git -c core.quotepath=false ls-files)
if ($LASTEXITCODE -ne 0 -or $files.Count -eq 0) {
    throw 'Could not read staged repository paths.'
}

$allowedRoot = '^(?:\.editorconfig|\.gitattributes|\.gitignore|README\.md|AGENTS\.md|Directory\.Build\.props|Rigarus\.sln|global\.json)$'
$allowedSource = '^(?:src|tests)/[A-Za-z0-9_.-]+/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:cs|xaml|csproj|json)$'
$allowedBackend = '^src/Rigarus\.Backend/(?:pyproject\.toml|uv\.lock|tests/fixtures/legacy_ef_schema\.sql|(?:rigarus_backend|tests)/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py)$'
$allowedTauri = '^src/Rigarus\.Tauri/(?:index\.html|(?:package(?:-lock)?|tsconfig)\.json|src/[A-Za-z0-9_-]+\.(?:ts|tsx|css)|tests/[A-Za-z0-9_-]+\.test\.mjs|src-tauri/(?:Cargo\.(?:toml|lock)|build\.rs|tauri\.conf\.json|icons/icon\.ico|src/[A-Za-z0-9_-]+\.rs))$'
$allowedDocs = '^(?:docs/|samples/synthetic-only/)(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.md$'
$allowedAutomation = '^(?:\.github/(?:workflows/(?:ci|c2a-native)\.yml|pull_request_template\.md|ISSUE_TEMPLATE/(?:config\.yml|feature\.yml|bug\.yml))|\.config/dotnet-tools\.json|scripts/[A-Za-z0-9_.-]+\.ps1|scripts/(?:new_rigarus_portable_zip|test_portable_zip)\.py)$'
$allowedNativeProbe = '^tests/Rigarus\.NativeCapability/(?:Cargo\.(?:toml|lock)|build\.rs|tauri\.conf\.json|src/(?:main|diagnostic)\.rs|web/index\.html)$'
# Owner-requested native EXE evidence: visually reviewed synthetic captures only.
# Exact paths AND staged blob identities; this does not allow arbitrary images.
$nativeEvidence = [System.Collections.Generic.Dictionary[string,string]]::new([System.StringComparer]::Ordinal)
$reviewedNativeEvidence = @{
    'docs/acceptance/native-168/final171-employee-week.jpg' = 'bff70839dbc2498c8b0cdb1b9e930c8c21f695ab'
    'docs/acceptance/native-168/final171-project-directory.jpg' = '330af3edf27e31198d70adcaa1fc0b909068b026'
    'docs/acceptance/native-168/final171-assign.jpg' = 'b5ac7ce72572bab9e3079e3559f6ec85bd28f52b'
    'docs/acceptance/native-168/final171-cancel.jpg' = 'a2f07b0ad5f96bc08f058cefcda7d1c4dabde899'
    'docs/acceptance/native-168/final171-calendar-legacy.jpg' = '1dfebdfec9e96d0c27d4403308506c13bef7610c'
    'docs/acceptance/native-168/followup-employee-week.jpg' = '300bda5f9078b5a3a554835759504a5c96c17410'
    'docs/acceptance/native-168/followup-employee-switched.jpg' = '2eff8b118af1eabaf681b1948696c971fdb934ab'
    'docs/acceptance/native-168/followup-calendars.jpg' = '609613e46fb20d7522586d9114ab465418ed7031'
    'docs/acceptance/native-168/followup-project-directory.jpg' = '69ff24f490b761b0e0c0a10aeb80559b78a4ed1f'
    'docs/acceptance/native-168/followup-assign-full-day.jpg' = '705d5fc4b94621b936f4399cdabb02279f810da5'
    'docs/acceptance/native-168/followup-assign-cancel.jpg' = '72280a38c1bfabe0c111dfc3dd774c4754578f3f'
    'docs/acceptance/native-168/followup-legacy.jpg' = '885cc005a1e7713dc904eedd9bdb8a49bf7cc88b'
    'docs/acceptance/native-168/followup-weekend-spacing.jpg' = 'afcb76f93ca7177e1b7df35e8e5d2de9f4846c83'
    'docs/acceptance/native-168/before-1w.jpg' = 'cc9ed9b358d7b92a17eb013981395fea10643efa'
    'docs/acceptance/native-168/before-projects.jpg' = 'f154d3de8926131f9a9713e64529951ff458d234'
    'docs/acceptance/native-168/before-people.jpg' = '0f01390c0e8770c2b6ba986c4b62da68d789b4bb'
    'docs/acceptance/native-168/final-schedule.jpg' = 'bb2fe86b0de2c95f51eb7bdc9feb4c8742243e56'
    'docs/acceptance/native-168/final-4weeks.jpg' = '161d2e70d44bca90468df98495eb8b7c845c1d48'
    'docs/acceptance/native-168/final-gantt.jpg' = 'ae3cf6717c4730203cd5dc4487a95866af338254'
    'docs/acceptance/native-168/final-gantt-52-end.jpg' = 'f0e04ad4275e63bae3a12f61475f673e0644173e'
    'docs/acceptance/native-168/final-locate-cue.jpg' = 'ff29e9b7833919adf08d23403453a1be2c36f2dc'
    'docs/acceptance/native-168/final-locate-cleared.jpg' = '848daa8366bb321ff47e579b315db82a4d3836d9'
    'docs/acceptance/native-168/final-detail.jpg' = '6287593dd09e6d1f18a3b738c9992c76edf850f9'
    'docs/acceptance/native-168/final-review.jpg' = 'c4c84fb6ece498160e50f4342648a07374fc4a30'
    'docs/acceptance/native-168/final-rig.jpg' = '68ce432c40c35a5705bedd818054c0acad220805'
    'docs/acceptance/native-168/final-crew.jpg' = '82b89b4ca433aac7f3194569a9d3706765ed8661'
    'docs/acceptance/native-168/final-attention.jpg' = '92d9aeb62cb28413e039ea71dc6f02405b5395ea'
    'docs/acceptance/native-168/final-weekend.jpg' = 'ff950fcd84779daee0e24f2edc51d784f864ef5a'
    'docs/acceptance/native-168/final-employee-week.jpg' = '630b68dd7577149b5a12f6f98b93985eebc55567'
    'docs/acceptance/native-168/final-export-preview.jpg' = '11878a303f911a8a7eedb2929214f398cc1ef361'
    'docs/acceptance/native-168/final-projects.jpg' = '8ccf4a36af2c008e9f5137942634a212bcd94ac4'
    'docs/acceptance/native-168/final-projects-page2.jpg' = '7169efdbfdafdb9175e874bb972919e0013bdf39'
    'docs/acceptance/native-168/final-people.jpg' = '8871d543d082c6af1809c352a8cd854c6accafcc'
    'docs/acceptance/native-168/final-month-limits.jpg' = '20a1d1a96a67a2ec12f13cc2e9897ad1904ee080'
    'docs/acceptance/native-168/final-data.jpg' = '29023cbe34e74f6ccf91410f53174710ec58fcb3'
    'docs/acceptance/native-168/final-backups.jpg' = 'a239f4d3efe6963b07b22ea6469b297837e13674'
    'docs/acceptance/native-168/final-reports.jpg' = 'b9bb9d8797c9126ce94714303fb4e49759fd6722'
}
foreach ($entry in $reviewedNativeEvidence.GetEnumerator()) {
    $nativeEvidence.Add($entry.Key, $entry.Value)
}
foreach ($file in $files) {
    if ($nativeEvidence.ContainsKey($file)) {
        $staged = @(git ls-files --stage -- $file)
        if ($LASTEXITCODE -ne 0 -or $staged.Count -ne 1 -or
            $staged[0] -cne ("100644 {0} 0`t{1}" -f $nativeEvidence[$file], $file)) {
            throw "Native evidence differs from the reviewed synthetic capture: $file"
        }
        continue
    }
    if ($file -match '(?i)(RIGARUS_OFFLINE_WINDOWS_PROJECT_PLAN|RIGARUS_DEVELOPMENT_DEMO_DELIVERY_PLAYBOOK|chat[-_ ]?export|/(?:data|attachments|logs|backups|imports|exports|bin|obj)/)' -or
        ($file -cnotmatch $allowedRoot -and $file -cnotmatch $allowedSource -and
         $file -cnotmatch $allowedBackend -and $file -cnotmatch $allowedTauri -and
         $file -cnotmatch $allowedDocs -and $file -cnotmatch $allowedAutomation -and
         $file -cnotmatch $allowedNativeProbe)) {
        throw "Unexpected staged path: $file"
    }
}

$secretPattern = '(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[A-Z0-9]{16})'
$matches = @(git grep --cached -I -l -E -e $secretPattern -- .)
switch ($LASTEXITCODE) {
    0 { throw "Possible secret detected in staged files: $($matches -join ', ')" }
    1 { Write-Host "Privacy scan passed for $($files.Count) staged paths." }
    default { throw 'The staged content scan could not run.' }
}

# Git grep returns 1 for no matches. Report successful validation to the caller.
exit 0
