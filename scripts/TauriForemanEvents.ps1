# Optional target-only observer; callback never reads a provider or sends input.
if (-not ('RigarusForemanEvents' -as [type])) {
    Add-Type -ReferencedAssemblies @('UIAutomationClient', 'UIAutomationTypes', 'WindowsBase') -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Windows.Automation;
public sealed class RigarusForemanEvents : IDisposable {
 readonly AutomationElement choice,save;
 readonly AutomationPropertyChangedEventHandler choiceHandler,saveHandler;
 readonly Stopwatch clock=Stopwatch.StartNew(); readonly object gate=new object();
 readonly List<string[]> rows=new List<string[]>(); bool disposed;
 void Capture(string owner,AutomationPropertyChangedEventArgs e) {
  lock(gate) {
   if(disposed || clock.ElapsedMilliseconds>45000 || rows.Count>=256)return;
   rows.Add(new string[]{owner,clock.ElapsedMilliseconds.ToString(),e.Property.ProgrammaticName,
      e.OldValue==null?null:e.OldValue.ToString(),e.NewValue==null?null:e.NewValue.ToString()});
  }
 }
 public RigarusForemanEvents(AutomationElement choice,AutomationElement save) {
  if(choice==null || save==null)throw new ArgumentException("Missing Foreman targets");
  this.choice=choice;this.save=save;
  choiceHandler=(s,e)=>Capture("foreman-employee",e);
  saveHandler=(s,e)=>Capture("Save Foreman",e);
  Automation.AddAutomationPropertyChangedEventHandler(choice,TreeScope.Element,choiceHandler,
    ValuePattern.ValueProperty,ExpandCollapsePattern.ExpandCollapseStateProperty,AutomationElement.HasKeyboardFocusProperty);
  try {Automation.AddAutomationPropertyChangedEventHandler(save,TreeScope.Element,saveHandler,AutomationElement.IsEnabledProperty);}
  catch {Automation.RemoveAutomationPropertyChangedEventHandler(choice,choiceHandler);throw;}
 }
 public string[][] Drain(){lock(gate){var result=rows.ToArray();rows.Clear();return result;}}
 public void Dispose(){lock(gate){if(disposed)return;disposed=true;}
  try{Automation.RemoveAutomationPropertyChangedEventHandler(choice,choiceHandler);}
  finally{Automation.RemoveAutomationPropertyChangedEventHandler(save,saveHandler);}
 }
}
'@
}

function Start-ForemanEvents($Window) {
    if ($Window.Current.NativeWindowHandle -ne $script:uiaOwnedHandle.ToInt64() -or
        $Window.Current.ProcessId -ne $process.Id) { throw 'Foreman observer requires exact owned HWND/PID.' }
    $control = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.PropertyCondition]::new($automationId, 'foreman-employee'))
    $button = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new($name, 'Save Foreman'),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button)))
    [RigarusForemanEvents]::new($control, $button)
}

function Stop-ForemanEvents($Observer) {
    if (-not $Observer) { return }
    try {
        foreach ($row in $Observer.Drain()) {
            Write-UiaDiagnostic 'foreman-property-event' @{ owner = $row[0]; elapsedMs = [int]$row[1]
                property = $row[2]; oldValue = Protect-UiaDiagnosticText $row[3]; newValue = Protect-UiaDiagnosticText $row[4] }
        }
    }
    finally { $Observer.Dispose() }
}
