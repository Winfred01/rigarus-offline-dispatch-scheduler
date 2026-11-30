# Failure-only read. No focus, input, Save, request or database mutation.
function Write-EmployeeFailureEvidence($Window, [string]$Operation) {
    if (-not $script:uiaOwnedHandle -or $Window.Current.NativeWindowHandle -ne $script:uiaOwnedHandle.ToInt64() -or
        $Window.Current.ProcessId -ne $process.Id) { throw 'Employee evidence requires exact owned HWND/PID.' }
    $record = [ordered]@{ owner = 'employee-save'; operation = $Operation
        stage = 'after-failure'; dirty = 'Not exposed'; request = 'Not observed'
        window = Get-UiaElementSnapshot $Window; fields = @() }
    foreach ($id in @('employee-name', 'employee-home-crew', 'employee-skill', 'employee-foreman-eligible', 'employee-active')) {
        $field = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::AutomationIdProperty, $id))
        $row = @{ id = $id; state = Get-UiaElementSnapshot $field }
        if ($field) { $row.required = [string]$field.GetCurrentPropertyValue([Windows.Automation.AutomationElement]::IsRequiredForFormProperty, $true) }
        $record.fields += $row
    }
    $focused = Get-UiaFocusedElement
    if ($focused -and $focused.Current.AutomationId -like 'employee-*') { $record.focus = Get-UiaElementSnapshot $focused }
    $record.messages = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants,[Windows.Automation.Condition]::TrueCondition) |
        Where-Object { $_.Current.Name -match 'required|Please select|Select a level|Select a crew|Employee saved|must|Unable' } |
        Select-Object -First 16 | ForEach-Object { Protect-UiaDiagnosticText $_.Current.Name })
    Write-UiaDiagnostic 'employee-failure-evidence' $record
}
